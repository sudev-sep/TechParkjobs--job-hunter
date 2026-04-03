from rest_framework import generics
from rest_framework.filters import SearchFilter
from .models import Job
from .serializers import JobSerializer

class JobList(generics.ListAPIView):
    serializer_class = JobSerializer
    filter_backends = [SearchFilter]
    search_fields = ['title', 'company_name', 'location'] 
    

    def get_queryset(self):
        jobs = Job.objects.filter(is_active=True)
        
        print(f"\n--- 🚀 SENDING {jobs.count()} JOBS TO ANGULAR ---")
        for job in jobs:
            print(f"✅ {job.title} | {job.company_name} | {job.location}")
        print("------------------------------------------\n")
        
        return jobs
    


class JobDetail(generics.RetrieveAPIView):
    queryset = Job.objects.filter(is_active=True)
    serializer_class = JobSerializer
    lookup_field = 'id'