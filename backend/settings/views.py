from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .serializers import SeoSettingSerializer, HeaderSettingSerializer
from .services import SettingService


class SeoSettingDetailView(generics.RetrieveAPIView):
    serializer_class = SeoSettingSerializer
    permission_classes = [permissions.AllowAny]

    def get_object(self):
        return SettingService.get_seo_settings()


class HeaderSettingDetailView(generics.RetrieveAPIView):
    serializer_class = HeaderSettingSerializer
    permission_classes = [permissions.AllowAny]

    def get_object(self):
        return SettingService.get_header_settings()


class SeoSettingCreateView(generics.CreateAPIView):
    serializer_class = SeoSettingSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        settings_obj = SettingService.create_seo_settings(serializer.validated_data)
        output = self.get_serializer(settings_obj)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class HeaderSettingCreateView(generics.CreateAPIView):
    serializer_class = HeaderSettingSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        settings_obj = SettingService.create_header_settings(serializer.validated_data)
        output = self.get_serializer(settings_obj)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)
