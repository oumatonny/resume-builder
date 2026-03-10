from .models import Resume
from datetime import datetime, timedelta

def resume_stats(request):
    if request.user.is_authenticated:
        resumes = Resume.objects.filter(user=request.user)
        first_day = datetime.now().replace(day=1)
        return {
            'resumes_this_month': resumes.filter(created_at__gte=first_day).count(),
            'resumes_with_cover': resumes.exclude(cover_letter__isnull=True).exclude(cover_letter='').count(),
        }
    return {}