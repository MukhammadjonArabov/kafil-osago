from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

User = get_user_model()


class Command(BaseCommand):
    help = 'Initialize the project with seed data'

    def handle(self, *args, **options):
        # Check if migrations are applied
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        
        if plan:
            self.stdout.write(
                self.style.WARNING('Please run migrations first: python manage.py migrate')
            )
            return

        # Create test superuser
        if not User.objects.filter(phone='+998901234567').exists():
            User.objects.create_superuser(
                phone='+998901234567',
                password='admin123'
            )
            self.stdout.write(
                self.style.SUCCESS('Superuser created: +998901234567 / admin123')
            )
        else:
            self.stdout.write(self.style.WARNING('Superuser already exists'))

        self.stdout.write(self.style.SUCCESS('Project initialized successfully!'))
