from django.shortcuts import get_object_or_404
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from portfolio.views import ContentView

from .models import Course
from .serializers import CourseSerializer, full_course


class CourseListView(ContentView):
    def get(self, request):
        return Response({"items": CourseSerializer(self.courses(), many=True, context=self.context).data})


class CourseView(ContentView):
    def get(self, request, slug):
        course = get_object_or_404(Course.objects.prefetch_related("topics"), slug=slug)
        draft = not Course.objects.visible().filter(pk=course.pk).exists()
        if draft and not course.opens_with(request.query_params.get("preview", "")):
            raise NotFound
        return Response(full_course(course, self.context, draft))
