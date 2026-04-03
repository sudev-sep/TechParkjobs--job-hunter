import os
import threading
from django.apps import AppConfig
from django.core.management import call_command

class EpsilonConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'epsilon'

    def ready(self):
        # 1. THE SAFEGUARD: This ensures it only runs ONCE, ignoring the auto-reloader
        if os.environ.get('RUN_MAIN', None) != 'true':
            
            # 2. THE BACKGROUND FUNCTION
            def auto_scrape():
                print("\n [Background Task] Auto-Scraper initialized...")
                try:
                    # This calls your exact custom command!
                    call_command('scrape_techparks') 
                except Exception as e:
                    print(f"\n [Background Task] Auto-Scrape failed: {e}")

            # 3. THE THREAD: Start the function in the background so it doesn't freeze Django
            # daemon=True means if you shut down Django, it will kill the scraper too.
            threading.Thread(target=auto_scrape, daemon=True).start()
