# Run by ops/add-tasks.sh inside Django. Reads content/tasks/tasks.json from stdin.
import json
import sys

from django.db import transaction

from contribute.models import Task

added = known = 0
# All or nothing. A task that is already in the database stays as the owner left it.
with transaction.atomic():
    for position, fields in enumerate(json.load(sys.stdin), 1):
        if Task.objects.filter(url=fields["url"]).exclude(state=Task.State.FOUND).exists():
            known += 1
            continue
        task = Task.objects.filter(url=fields["url"]).first() or Task()
        for name, value in {"state": Task.State.SHOWN, "position": position, **fields}.items():
            setattr(task, name, value)
        task.full_clean()
        task.save()
        added += 1

print(f"Added {added} tasks, {known} were already there. On the site now: {Task.objects.visible().count()}")
