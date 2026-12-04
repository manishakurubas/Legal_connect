

from django.contrib.auth import authenticate

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.parsers import MultiPartParser, FormParser

from .models import User, ConsultationRequest, LawyerProfile

from .serializers import (
    ConsultationRequestSerializer,
    ClientRegistrationSerializer,
    LawyerRegistrationSerializer,
    InstitutionRegistrationSerializer,
    LawyerProfileSerializer
)


# --------------------------------------------------
# APPROVED LAWYERS API
# --------------------------------------------------

class ApprovedLawyersView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):

        approved_lawyers = LawyerProfile.objects.filter(
            verification_status='APPROVED',
            user__role='LAWYER'
        ).select_related('user')

        lawyers_data = []

        for profile in approved_lawyers:

            picture_url = None

            if profile.profile_picture:
                picture_url = request.build_absolute_uri(
                    profile.profile_picture.url
                )

            lawyers_data.append({
                "lawyer_id": profile.user.id,
                "name": profile.user.get_full_name() or profile.user.username,
                "email": profile.user.email,
                "phone": profile.user.phone,
                "gender": profile.gender,
                "specialization": profile.specialization,
                "qualification": profile.qualifications,
                "experience_years": profile.experience,
                "location": profile.location,
                "consultation_fee": float(profile.consultation_fee),
                "languages": profile.languages,
                "verification_status": profile.verification_status,
                "profile_picture_url": picture_url
            })

        return Response({
            "count": len(lawyers_data),
            "lawyers": lawyers_data
        }, status=status.HTTP_200_OK)


# --------------------------------------------------
# CLIENT REGISTRATION API
# --------------------------------------------------

class ClientRegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = ClientRegistrationSerializer(
            data=request.data
        )

        if serializer.is_valid():

            user = serializer.save()

            return Response({
                "message": "Client account created successfully.",
                "user_id": user.id,
                "email": user.email,
                "role": user.role
            }, status=status.HTTP_201_CREATED)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# --------------------------------------------------
# LAWYER REGISTRATION API
# --------------------------------------------------

class LawyerRegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = LawyerRegistrationSerializer(
            data=request.data
        )

        if serializer.is_valid():

            user = serializer.save()

            return Response({
                "message": "Lawyer account created. Verification is pending.",
                "user_id": user.id,
                "email": user.email,
                "role": user.role,
                "verification_status": "PENDING"
            }, status=status.HTTP_201_CREATED)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# --------------------------------------------------
# INSTITUTION REGISTRATION API
# --------------------------------------------------

class InstitutionRegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = InstitutionRegistrationSerializer(
            data=request.data
        )

        if serializer.is_valid():

            user = serializer.save()

            return Response({
                "message": "Institution account created successfully.",
                "user_id": user.id,
                "email": user.email,
                "role": user.role
            }, status=status.HTTP_201_CREATED)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# --------------------------------------------------
# CLIENT LOGIN API
# --------------------------------------------------

class ClientLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get('email', '').strip().lower()
        password = request.data.get('password', '')

        if not email or not password:

            return Response({
                "error": "Email and password are required."
            }, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is None:

            return Response({
                "error": "Invalid email or password."
            }, status=status.HTTP_401_UNAUTHORIZED)

        if user.role != 'CLIENT':

            return Response({
                "error": "This account does not belong to the Client portal."
            }, status=status.HTTP_403_FORBIDDEN)

        token, created = Token.objects.get_or_create(user=user)

        return Response({
            "message": "Client login successful.",
            "token": token.key,
            "user_id": user.id,
            "email": user.email,
            "role": user.role
        }, status=status.HTTP_200_OK)


# --------------------------------------------------
# LAWYER LOGIN API
# --------------------------------------------------

class LawyerLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get('email', '').strip().lower()
        password = request.data.get('password', '')

        if not email or not password:

            return Response({
                "error": "Email and password are required."
            }, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is None:

            return Response({
                "error": "Invalid email or password."
            }, status=status.HTTP_401_UNAUTHORIZED)

        if user.role != 'LAWYER':

            return Response({
                "error": "This account does not belong to the Lawyer portal."
            }, status=status.HTTP_403_FORBIDDEN)

        token, created = Token.objects.get_or_create(user=user)

        return Response({
            "message": "Lawyer login successful.",
            "token": token.key,
            "user_id": user.id,
            "email": user.email,
            "role": user.role,
            "verification_status": user.lawyer_profile.verification_status
        }, status=status.HTTP_200_OK)


# --------------------------------------------------
# INSTITUTION LOGIN API
# --------------------------------------------------

class InstitutionLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get('email', '').strip().lower()
        password = request.data.get('password', '')

        if not email or not password:

            return Response({
                "error": "Email and password are required."
            }, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is None:

            return Response({
                "error": "Invalid email or password."
            }, status=status.HTTP_401_UNAUTHORIZED)

        if user.role != 'INSTITUTION':

            return Response({
                "error": "This account does not belong to the Institution portal."
            }, status=status.HTTP_403_FORBIDDEN)

        token, created = Token.objects.get_or_create(user=user)

        return Response({
            "message": "Institution login successful.",
            "token": token.key,
            "user_id": user.id,
            "email": user.email,
            "role": user.role
        }, status=status.HTTP_200_OK)


# --------------------------------------------------
# LAWYER PROFILE API
# --------------------------------------------------

class LawyerProfileView(APIView):

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):

        user = request.user

        if user.role != 'LAWYER':

            return Response({
                "error": "Access denied. Lawyer account required."
            }, status=status.HTTP_403_FORBIDDEN)

        try:

            profile = user.lawyer_profile

            data = {
                "user_id": user.id,
                "name": user.get_full_name() or user.username,
                "email": user.email,
                "phone": user.phone,
                **LawyerProfileSerializer(
                    profile,
                    context={'request': request}
                ).data
            }

            return Response(
                data,
                status=status.HTTP_200_OK
            )

        except LawyerProfile.DoesNotExist:

            return Response({
                "error": "Lawyer profile not found."
            }, status=status.HTTP_404_NOT_FOUND)

    def patch(self, request):

        user = request.user

        if user.role != 'LAWYER':

            return Response({
                "error": "Access denied. Lawyer account required."
            }, status=status.HTTP_403_FORBIDDEN)

        try:

            profile = user.lawyer_profile

            if 'profile_picture' not in request.FILES:

                return Response({
                    "error": "Please select a profile picture."
                }, status=status.HTTP_400_BAD_REQUEST)

            serializer = LawyerProfileSerializer(
                profile,
                data={
                    'profile_picture': request.FILES['profile_picture']
                },
                partial=True,
                context={'request': request}
            )

            if serializer.is_valid():

                serializer.save()

                return Response({
                    "message": "Profile picture updated successfully.",
                    "profile_picture": serializer.data.get(
                        'profile_picture_url'
                    )
                }, status=status.HTTP_200_OK)

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        except LawyerProfile.DoesNotExist:

            return Response({
                "error": "Lawyer profile not found."
            }, status=status.HTTP_404_NOT_FOUND)


# --------------------------------------------------
# CLIENT CONSULTATION REQUEST API
# --------------------------------------------------

class ConsultationRequestView(APIView):

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):

        if request.user.role != "LAWYER":

            return Response({
                "error": "Only lawyers can update consultation requests."
            }, status=status.HTTP_403_FORBIDDEN)

        try:

            consultation = ConsultationRequest.objects.get(
                id=pk,
                lawyer=request.user
            )

        except ConsultationRequest.DoesNotExist:

            return Response({
                "error": "Consultation request not found."
            }, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get("status")

        if new_status not in ["ACCEPTED", "REJECTED"]:

            return Response({
                "error": "Status must be ACCEPTED or REJECTED."
            }, status=status.HTTP_400_BAD_REQUEST)

        if consultation.status != "PENDING":

            return Response({
                "error": "This request has already been processed."
            }, status=status.HTTP_400_BAD_REQUEST)

        consultation.status = new_status
        consultation.save()

        return Response({
            "message": f"Consultation request {new_status.lower()} successfully.",
            "request": ConsultationRequestSerializer(consultation).data
        }, status=status.HTTP_200_OK)

    def get(self, request):

        user = request.user

        if user.role == 'LAWYER':

            requests_list = ConsultationRequest.objects.filter(
                lawyer=user
            ).select_related(
                'client',
                'lawyer'
            ).order_by('-created_at')

        elif user.role == 'CLIENT':

            requests_list = ConsultationRequest.objects.filter(
                client=user
            ).order_by('-created_at')

        else:

            return Response({
                "error": "Access denied."
            }, status=status.HTTP_403_FORBIDDEN)

        serializer = ConsultationRequestSerializer(
            requests_list,
            many=True
        )

        requests_data = list(serializer.data)

        if user.role == 'LAWYER':

            for index, consultation in enumerate(requests_list):

                client = consultation.client

                requests_data[index]['client_name'] = (
                    client.get_full_name() or client.username
                )

                requests_data[index]['client_email'] = client.email

                requests_data[index]['client_phone'] = client.phone

        return Response(
            requests_data,
            status=status.HTTP_200_OK
        )

    def post(self, request):

        if request.user.role != 'CLIENT':

            return Response({
                "error": "Only clients can send consultation requests."
            }, status=status.HTTP_403_FORBIDDEN)

        lawyer_id = request.data.get('lawyer')
        legal_concern = request.data.get('legal_concern', '').strip()
        predicted_category = request.data.get('predicted_category', '')

        if not lawyer_id or not legal_concern:

            return Response({
                "error": "Lawyer ID and legal concern are required."
            }, status=status.HTTP_400_BAD_REQUEST)

        if len(legal_concern) > 10000:

            return Response({
                "error": "Legal concern is too long."
            }, status=status.HTTP_400_BAD_REQUEST)

        lawyer = User.objects.filter(
            id=lawyer_id,
            role='LAWYER'
        ).first()

        if not lawyer:

            return Response({
                "error": "Lawyer not found."
            }, status=status.HTTP_404_NOT_FOUND)

        if lawyer.lawyer_profile.verification_status != 'APPROVED':

            return Response({
                "error": "This lawyer is not currently verified."
            }, status=status.HTTP_400_BAD_REQUEST)

        consultation_request = ConsultationRequest.objects.create(
            client=request.user,
            lawyer=lawyer,
            legal_concern=legal_concern,
            predicted_category=predicted_category
        )

        serializer = ConsultationRequestSerializer(
            consultation_request
        )

        return Response({
            "message": "Consultation request sent successfully.",
            "request": serializer.data
        }, status=status.HTTP_201_CREATED)


# --------------------------------------------------
# ADMIN LOGIN API
# --------------------------------------------------

class AdminLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get('email', '').strip().lower()
        password = request.data.get('password', '')

        if not email or not password:

            return Response({
                "error": "Email and password are required."
            }, status=status.HTTP_400_BAD_REQUEST)

        admin_user = User.objects.filter(
            email__iexact=email
        ).first()

        if not admin_user:

            return Response({
                "error": "Invalid admin credentials."
            }, status=status.HTTP_401_UNAUTHORIZED)

        user = authenticate(
            request,
            username=admin_user.username,
            password=password
        )

        if (
            user is None
            or user.role != 'ADMIN'
            or not user.is_superuser
            or not user.is_active
        ):

            return Response({
                "error": "Access denied. Administrator account required."
            }, status=status.HTTP_403_FORBIDDEN)

        token, created = Token.objects.get_or_create(user=user)

        return Response({
            "message": "Admin login successful.",
            "token": token.key,
            "user_id": user.id,
            "email": user.email,
            "role": user.role
        }, status=status.HTTP_200_OK)


# --------------------------------------------------
# ADMIN LAWYER VERIFICATION API
# --------------------------------------------------

class LawyerVerificationView(APIView):

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def check_admin(self, request):

        return (
            request.user.role == 'ADMIN'
            and request.user.is_superuser
            and request.user.is_active
        )

    def get(self, request):

        if not self.check_admin(request):

            return Response({
                "error": "Administrator access required."
            }, status=status.HTTP_403_FORBIDDEN)

        profiles = LawyerProfile.objects.select_related(
            'user'
        ).order_by('-id')

        applications = []

        for profile in profiles:

            picture_url = None

            if profile.profile_picture:
                picture_url = request.build_absolute_uri(
                    profile.profile_picture.url
                )

            applications.append({
                "user_id": profile.user.id,
                "name": profile.user.get_full_name() or profile.user.username,
                "email": profile.user.email,
                "phone": profile.user.phone,
                "gender": profile.gender,
                "bar_council_number": profile.bar_council_number,
                "state_bar_council": profile.state_bar_council,
                "qualifications": profile.qualifications,
                "experience": profile.experience,
                "specialization": profile.specialization,
                "location": profile.location,
                "consultation_fee": str(profile.consultation_fee),
                "languages": profile.languages,
                "verification_status": profile.verification_status,
                "profile_picture_url": picture_url
            })

        return Response({
            "applications": applications,
            "pending_count": profiles.filter(
                verification_status='PENDING'
            ).count()
        }, status=status.HTTP_200_OK)

    def patch(self, request, lawyer_id):

        if not self.check_admin(request):

            return Response({
                "error": "Administrator access required."
            }, status=status.HTTP_403_FORBIDDEN)

        decision = request.data.get(
            'verification_status',
            ''
        ).upper()

        if decision not in ['APPROVED', 'REJECTED']:

            return Response({
                "error": "Status must be APPROVED or REJECTED."
            }, status=status.HTTP_400_BAD_REQUEST)

        try:

            profile = LawyerProfile.objects.get(
                user_id=lawyer_id
            )

        except LawyerProfile.DoesNotExist:

            return Response({
                "error": "Lawyer profile not found."
            }, status=status.HTTP_404_NOT_FOUND)

        profile.verification_status = decision
        profile.save()

        profile.user.is_verified = (decision == 'APPROVED')

        profile.user.save(
            update_fields=['is_verified']
        )

        return Response({
            "message": "Lawyer verification status updated successfully.",
            "lawyer_id": lawyer_id,
            "verification_status": decision
        }, status=status.HTTP_200_OK)
