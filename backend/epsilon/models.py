from django.db import models
from django.utils import timezone

class Job(models.Model):
    # Job Details
    title = models.CharField(max_length=255, help_text="e.g., Angular Frontend Developer, Python Backend")
    company_name = models.CharField(max_length=255, help_text="e.g., Labmentix, TCS, Infosys")
    hr_email = models.EmailField(max_length=255, blank=True, null=True, help_text="HR contact email if available")
    
    # Location
    LOCATION_CHOICES = [
        ('INFOPARK', 'Infopark, Kochi'),
        ('TECHNOPARK', 'Technopark, Trivandrum'),
        ('CYBERPARK', 'Cyberpark, Kozhikode'),
        ('REMOTE', 'Remote'),
        ('OTHER', 'Other / Multiple')
    ]
    location = models.CharField(max_length=20, choices=LOCATION_CHOICES, default='INFOPARK')
    
    # Fresher Specifics
    batch_eligible = models.CharField(max_length=100, help_text="e.g., 2025/2026 Passouts")
    experience_required = models.CharField(max_length=50, default="0-1 Years")
    
    # Application & Deadlines
    application_link = models.URLField(max_length=500, help_text="Direct link to workday/company portal")
    is_walk_in = models.BooleanField(default=False)
    application_deadline = models.DateTimeField(null=True, blank=True)
    
    # AI Prep Section (You can auto-fill this later with your Python scraper)
    ai_prep_notes = models.TextField(blank=True, help_text="e.g., Focus on SQL joins and Django ORM for this interview.")
    description = models.TextField(default="Full job description coming soon...", blank=True, null=True)
    
    # Metadata
    posted_on = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-posted_on'] # Newest jobs first automatically

    def __str__(self):
        return f"{self.company_name} - {self.title}"
        
    @property
    def is_closing_soon(self):
        if self.application_deadline:
            time_left = self.application_deadline - timezone.now()
            return timezone.timedelta(days=0) <= time_left <= timezone.timedelta(days=2)
        return False