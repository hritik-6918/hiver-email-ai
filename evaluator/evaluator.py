import os
import json
import argparse
import re
from openai import OpenAI

client = OpenAI()

def get_llm_score(customer_email, ground_truth, generated, key_points):
    prompt = f"""
    Evaluate the following AI-generated customer support reply based on the original email and the ground truth.
    
    Customer Email:
    Subject: {customer_email['subject']}
    Body: {customer_email['body']}
    
    Ground Truth Reply:
    {ground_truth}
    
    Key Points to Cover:
    {', '.join(key_points)}
    
    AI-Generated Reply:
    {generated}
    
    Score the generated reply on the following dimensions (0.0 to 1.0):
    1. Key Point Coverage: How many of the required key points were addressed?
    2. Tone & Professionalism: Is the tone empathetic, professional, and human?
    3. Accuracy: Does it provide correct information relative to the ground truth?
    4. Conciseness: Is it brief and to the point without losing essential info?
    
    Return the output ONLY as a JSON object with keys: "key_point_coverage", "tone_professionalism", "accuracy", "conciseness", and "feedback" (a brief explanation).
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-5-mini",
            messages=[
                {"role": "system", "content": "You are an expert quality assurance bot for customer support. Always return valid JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"Error in evaluation API: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Evaluate generated replies.")
    parser.add_argument("--input", type=str, default="results/generated_replies.json", help="Path to the generated replies JSON")
    parser.add_argument("--output", type=str, default="results/evaluation_report.json", help="Path to save the evaluation report")
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"Input file {args.input} not found.")
        return
        
    with open(args.input, "r") as f:
        data = json.load(f)
        
    results = []
    print(f"Evaluating {len(data)} replies...")
    
    for i, record in enumerate(data):
        print(f"[{i+1}/{len(data)}] Evaluating ID: {record['id']}")
        scores = get_llm_score(
            record['customer_email'],
            record['ground_truth_reply'],
            record['generated_reply'],
            record['key_points']
        )
        
        if scores:
            # Calculate overall score as average of dimensions
            overall = (scores['key_point_coverage'] + scores['tone_professionalism'] + 
                       scores['accuracy'] + scores['conciseness']) / 4 * 100
            
            result_record = record.copy()
            result_record['evaluation'] = scores
            result_record['overall_score'] = round(overall, 2)
            results.append(result_record)
        
    # Aggregate stats
    if results:
        avg_score = sum(r['overall_score'] for r in results) / len(results)
        report = {
            "summary": {
                "total_evaluated": len(results),
                "average_overall_score": round(avg_score, 2)
            },
            "detailed_results": results
        }
        
        os.makedirs(os.path.dirname(args.output), exist_ok=True)
        with open(args.output, "w") as f:
            json.dump(report, f, indent=2)
            
        print(f"Evaluation complete. Average score: {round(avg_score, 2)}")
        print(f"Report saved to {args.output}")

if __name__ == "__main__":
    main()
