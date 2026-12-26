from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from portfolio.models import Topic
from portfolio.views import PAGE_SIZE, ContentView

from .models import Program
from .serializers import FullProgramSerializer, ProgramSerializer


class ProgramListView(ContentView):
    def get(self, request):
        page = Paginator(self.programs(), PAGE_SIZE).get_page(request.query_params.get("page"))
        topics = Topic.objects.filter(program__in=Program.objects.visible()).distinct()
        return Response(
            {
                "items": ProgramSerializer(page.object_list, many=True, context=self.context).data,
                "topics": self.topic_data(topics),
                "page": page.number,
                "pages": page.paginator.num_pages,
            }
        )


class ProgramView(ContentView):
    def get(self, request, slug):
        program = get_object_or_404(Program.objects.prefetch_related("topics"), slug=slug)
        draft = not Program.objects.visible().filter(pk=program.pk).exists()
        if draft and not program.opens_with(request.query_params.get("preview", "")):
            raise NotFound
        return Response({**FullProgramSerializer(program, context=self.context).data, "draft": draft})
