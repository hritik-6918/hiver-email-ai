import os
import json
import time
from openai import OpenAI

client = OpenAI()

SCENARIOS = [
    "Billing & Invoices",
    "Technical Support",
    "Onboarding",
    "Feature Requests",
    "Cancellation / Churn",
    "Escalations",
    "Refund Requests",
    "Integration Issues",
    "Data / Privacy",
    "General Enquiry"
]

def generate_scenario_data(scenario, count=5):
    print(f"Generating data for scenario: {scenario}")
    prompt = f"""
    Generate {count} realistic customer support email threads for a SaaS company like Hiver (shared inbox for Gmail).
    Scenario Category: {scenario}
    
    For each thread, provide:
    1. A unique ID (e.g., "{scenario[:3].upper()}-001").
    2. Customer email subject.
    3. Customer email body.
    4. A high-quality ground-truth reply from a support agent.
    5. A list of 3-4 key points that MUST be covered in the reply.
    
    Return the output as a JSON object with a key "threads" which is a list of objects.
    Each object must have: "id", "category", "customer_email", "ground_truth_reply", "key_points".
    "customer_email" should be an object with "subject" and "body".
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-5-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that generates structured synthetic data for customer support training. Always return valid JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        if not content:
            print(f"Empty response for {scenario}")
            return []
            
        data = json.loads(content)
        if "threads" in data:
            return data["threads"]
        elif isinstance(data, list):
            return data
        else:
            # Try to find any list in the dict
            for val in data.values():
                if isinstance(val, list):
                    return val
            return []
    except Exception as e:
        print(f"Error in API call for {scenario}: {e}")
        return []

def main():
    full_dataset = []
    for scenario in SCENARIOS:
        scenario_data = generate_scenario_data(scenario)
        if scenario_data:
            full_dataset.extend(scenario_data)
            print(f"Successfully added {len(scenario_data)} records for {scenario}")
        else:
            print(f"Failed to generate data for {scenario}")
        time.sleep(1)
            
    output_path = os.path.join(os.path.dirname(__file__), "dataset.json")
    with open(output_path, "w") as f:
        json.dump(full_dataset, f, indent=2)
    print(f"Dataset generated with {len(full_dataset)} records at {output_path}")

if __name__ == "__main__":
    main()
