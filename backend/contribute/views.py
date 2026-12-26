from rest_framework.response import Response

from portfolio.models import Post
from portfolio.views import ContentView

from .models import Task
from .serializers import TaskSerializer


class TaskListView(ContentView):
    """Every open task. ?kind=code leaves only one kind."""

    # The article that explains the first contribution. Without it the page simply has no link.
    GUIDE = "first-open-source-contribution"

    def get(self, request):
        tasks = Task.objects.visible()
        used = set(tasks.values_list("kind", flat=True))
        kind = request.query_params.get("kind")
        guide = Post.objects.visible().filter(slug=self.GUIDE).first()
        return Response(
            {
                "items": TaskSerializer(tasks.filter(kind=kind) if kind in used else tasks, many=True, context=self.context).data,
                "kinds": [value for value in Task.Kind.values if value in used],
                "guide": guide.slug if guide else None,
            }
        )
