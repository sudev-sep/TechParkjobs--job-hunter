import time
import requests
import json
from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from epsilon.models import Job

from google import genai 
# PASTE YOUR API KEY HERE:
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

class Command(BaseCommand):
    help = 'Scrapes multiple Tech Parks and uses Gemini to format and save the jobs.'

    def handle(self, *args, **kwargs):
        self.stdout.write("Starting Multi-Park AI extraction...")

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        # 1. THE URL ROSTER
        tech_parks = [
            {
                "name": "INFOPARK", 
                "url": "https://infopark.in/companies/job-search"
            },
            {
                "name": "TECHNOPARK", 
                "url": "https://technopark.in/api/paginated-jobs?page=1&search=&type=" 
            },
            {
                "name": "CYBERPARK", 
                "url": "https://cyberparks.in/jm-ajax/get_listings/" 
            }
        ]

        for park in tech_parks:
            target_url = park["url"]
            park_name = park["name"]
            
            self.stdout.write(f"\n🚀 --- Now scraping: {park_name} --- 🚀")

            try:
                response = requests.get(target_url, headers=headers)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                for script in soup(["script", "style", "nav", "footer"]):
                    script.extract()
                    
                raw_text = soup.get_text(separator=" ", strip=True)
                self.stdout.write(f"Downloaded {len(raw_text)} characters for {park_name}.")
                self.stdout.write(f"Sending to Gemini...")
                
                # 1. UPDATED PROMPT: Forces Gemini to format the URL perfectly
                prompt = f"""
                You are a data extraction assistant. I am giving you the raw text or JSON from a tech park jobs page.
                Extract up to 5 recent IT/Software job postings from this text.
                
                Return ONLY a valid JSON Array of objects. Do not use markdown blocks like ```json.
                Each object must have these exact keys:
                - title (string)
                - company_name (string)
                - location (string: Must be exactly '{park_name}')
                - batch_eligible (string: e.g. "Any Degree", "B.Tech", or "Not Specified")
                - experience_required (string: e.g. "0-1 Years", "2+ Years", or "Fresher")
                - is_walk_in (boolean: true if it mentions walk-in, false otherwise)
                - application_link (string: Extract the specific URL to view this job. Look for 'href' links. Ensure it is a complete URL starting with 'https://'. If you find a relative link, prepend the base website URL. If none exists, return "{target_url}")
                - description (string: Based on the title and company, write a professional 3-to-4 sentence job description including likely responsibilities and skills required.)
                - hr_email (string: Search the text for any email addresses used for applying, sending resumes, or contacting HR. If none exists, return null.)
                
                Raw Text: {raw_text[:150000]}
                """
                
                ai_response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                )
                
                try:
                    jobs_list = json.loads(ai_response.text)
                    
                    for job_data in jobs_list:
                        
                        # 2. CLEAN THE URL: Removes the weird \/ slashes from Cyberpark's JSON
                        raw_link = job_data.get('application_link', target_url)
                        clean_link = raw_link.replace('\\/', '/') 

                        # 3. UPDATE OR CREATE: Overwrites the old, broken data!
                        Job.objects.update_or_create(
                            title=job_data.get('title', 'Unknown Title'),
                            company_name=job_data.get('company_name', 'Unknown Company'),
                            defaults={
                                'location': park_name, 
                                'batch_eligible': job_data.get('batch_eligible', 'Not Specified'),
                                'experience_required': job_data.get('experience_required', 'Not Specified'),
                                'is_walk_in': job_data.get('is_walk_in', False),
                                'application_link': clean_link,
                                'description': job_data.get('description', 'Full job description coming soon...'),
                                'hr_email': job_data.get('hr_email')
                            }
                        )
                        self.stdout.write(self.style.SUCCESS(f"✅ Saved/Updated: {job_data.get('title')} at {job_data.get('company_name')}"))
                    
                except json.JSONDecodeError:
                    self.stdout.write(self.style.ERROR(f"Gemini did not return valid JSON for {park_name}."))

            # 🚨 THIS WAS THE MISSING BLOCK AT THE BOTTOM 🚨
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Scraper failed for {park_name}: {e}"))
                continue 

            # Polite scraping rule: wait 3 seconds before hitting the next website
            time.sleep(3)
            
        self.stdout.write(self.style.SUCCESS("\n🎉 All parks scraped successfully!"))