from rest_framework import serializers
from .models import Job

class JobSerializer(serializers.ModelSerializer):
    closing_soon = serializers.BooleanField(source='is_closing_soon', read_only=True)
    
    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company_name', 'location', 
            'batch_eligible', 'experience_required', 
            'application_link', 'is_walk_in', 'application_deadline', 
            'ai_prep_notes', 'posted_on', 'closing_soon', 'hr_email'
        ]