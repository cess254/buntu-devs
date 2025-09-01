from django.core.management.base import BaseCommand
from django.urls import get_resolver, URLPattern, URLResolver


class Command(BaseCommand):
    help = "List all registered URL patterns with their names"

    def handle(self, *args, **options):
        resolver = get_resolver()
        self._walk_patterns(resolver.url_patterns)

    def _walk_patterns(self, patterns, prefix=""):
        for pattern in patterns:
            if isinstance(pattern, URLPattern):  # actual route
                self.stdout.write(
                    f"{pattern.name} -> {prefix}{pattern.pattern}"
                )
            elif isinstance(pattern, URLResolver):  # included urls
                self._walk_patterns(pattern.url_patterns, prefix + str(pattern.pattern))
