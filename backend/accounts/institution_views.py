
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication


class InstitutionProfileView(APIView):

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        if user.role != 'INSTITUTION':

            return Response({
                "error": "Access denied. Institution account required."
            }, status=status.HTTP_403_FORBIDDEN)

        try:

            profile = user.institution_profile

            return Response({

                "user_id": user.id,

                "organization_name": profile.institution_name,

                "institution_type": profile.institution_type,

                "contact_person": profile.contact_person,

                "email": user.email,

                "phone": user.phone,

                "username": user.username

            }, status=status.HTTP_200_OK)

        except Exception:

            return Response({

                "error": "Unable to retrieve institution profile."

            }, status=status.HTTP_404_NOT_FOUND)