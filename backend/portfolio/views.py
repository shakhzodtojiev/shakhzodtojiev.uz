from django.db import connection
from rest_framework import generics
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import Link, Profile, Project
from .serializers import LinkSerializer, MessageSerializer, ProfileSerializer, ProjectSerializer


class SiteView(APIView):
    """Bosh sahifaga kerak hamma narsa, bitta so'rovda."""

    def get(self, request):
        lang = "en" if request.query_params.get("lang") == "en" else "uz"
        context = {"lang": lang}
        profile = Profile.objects.first()
        if profile is None:
            raise NotFound("Profil hali kiritilmagan.")
        projects = Project.objects.filter(published=True)
        return Response(
            {
                "profile": ProfileSerializer(profile, context=context).data,
                "links": LinkSerializer(Link.objects.all(), many=True).data,
                "projects": ProjectSerializer(projects, many=True, context=context).data,
            }
        )


class MessageCreateView(generics.CreateAPIView):
    serializer_class = MessageSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "messages"


class HealthView(APIView):
    def get(self, request):
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return Response({"status": "ok"})
