import os
import json
import argparse
from openai import OpenAI

client = OpenAI()

SYSTEM_PROMPT = """
You are a senior customer-support specialist at Hiver, a SaaS company that provides
shared-inbox tooling inside Gmail. Your replies must:
- Open with a warm, personalised acknowledgment of the customer's specific issue.
- Provide a clear, actionable resolution or next step.
- Be concise (under 150 words unless complexity demands more).
- Maintain a professional yet human tone — no corporate jargon.
- Close with an offer to help further and a professional sign-off.
"""

def generate_reply(subject, body, category=None):
    prompt = f"Subject: {subject}\n\nBody: {body}"
    if category:
        prompt = f"Category: {category}\n\n" + prompt
        
    try:
        response = client.chat.completions.create(
            model="gpt-5-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error generating reply: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Generate AI replies for customer emails.")
    parser.add_argument("--dataset", type=str, help="Path to the dataset JSON file")
    parser.add_argument("--output", type=str, default="results/generated_replies.json", help="Path to save the generated replies")
    args = parser.parse_args()
    
    if not args.dataset:
        print("Please provide a dataset path.")
        return
        
    with open(args.dataset, "r") as f:
        dataset = json.load(f)
        
    results = []
    print(f"Generating replies for {len(dataset)} emails...")
    
    for i, record in enumerate(dataset):
        print(f"[{i+1}/{len(dataset)}] Generating reply for ID: {record['id']}")
        reply = generate_reply(
            record['customer_email']['subject'],
            record['customer_email']['body'],
            record.get('category')
        )
        
        result_record = record.copy()
        result_record['generated_reply'] = reply
        results.append(result_record)
        
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(results, f, indent=2)
        
    print(f"Generated replies saved to {args.output}")

if __name__ == "__main__":
    main()
