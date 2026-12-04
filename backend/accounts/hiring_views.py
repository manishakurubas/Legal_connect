

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from django.shortcuts import get_object_or_404

from .models import HiringRequirement, LawyerApplication


def get_institution_name(institution):
    if hasattr(institution, 'institution_profile'):
        return institution.institution_profile.institution_name
    return institution.username


def get_lawyer_details(lawyer):
    details = {
        "id": lawyer.id,
        "name": lawyer.get_full_name() or lawyer.username,
        "username": lawyer.username,
        "email": lawyer.email,
        "phone": lawyer.phone,
        "specialization": "",
        "experience": "",
        "qualifications": "",
        "location": "",
        "languages": "",
    }

    if hasattr(lawyer, 'lawyer_profile'):
        profile = lawyer.lawyer_profile
        details.update({
            "specialization": profile.specialization,
            "experience": profile.experience,
            "qualifications": profile.qualifications,
            "location": profile.location,
            "languages": profile.languages,
        })

    return details


class HiringRequirementView(APIView):

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        if user.role == 'INSTITUTION':
            requirements = HiringRequirement.objects.filter(
                institution=user
            ).order_by('-created_at')

        elif user.role == 'LAWYER':
            requirements = HiringRequirement.objects.filter(
                status='OPEN'
            ).order_by('-created_at')

        else:
            return Response(
                {"error": "Access denied."},
                status=status.HTTP_403_FORBIDDEN
            )

        data = []

        for requirement in requirements:
            data.append({
                "id": requirement.id,
                "institution_name": get_institution_name(
                    requirement.institution
                ),
                "title": requirement.title,
                "legal_category": requirement.legal_category,
                "description": requirement.description,
                "required_experience": requirement.required_experience,
                "experience_range": requirement.experience_range,
                "location": requirement.location,
                "budget": requirement.budget,
                "hiring_type": requirement.hiring_type,
                "status": requirement.status,
                "created_at": requirement.created_at,
            })

        return Response(data, status=status.HTTP_200_OK)

    def post(self, request):

        user = request.user

        if user.role != 'INSTITUTION':
            return Response(
                {"error": "Only institutions can post hiring requirements."},
                status=status.HTTP_403_FORBIDDEN
            )

        title = request.data.get('title')
        legal_category = request.data.get('legal_category')
        description = request.data.get('description')

        experience_range = request.data.get('experience_range', '')
        location = request.data.get('location', '')
        budget = request.data.get('budget', '')
        hiring_type = request.data.get('hiring_type', '')

        required_experience = request.data.get(
            'required_experience', 0
        )

        if not title or not legal_category or not description:
            return Response(
                {
                    "error": "Title, legal category and description are required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            required_experience = int(required_experience)

            if required_experience < 0:
                return Response(
                    {"error": "Experience cannot be negative."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        except (ValueError, TypeError):
            return Response(
                {"error": "Experience must be a valid number."},
                status=status.HTTP_400_BAD_REQUEST
            )

        requirement = HiringRequirement.objects.create(
            institution=user,
            title=title,
            legal_category=legal_category,
            description=description,
            required_experience=required_experience,
            experience_range=experience_range,
            location=location,
            budget=budget,
            hiring_type=hiring_type
        )

        return Response(
            {
                "message": "Hiring requirement published successfully.",
                "requirement": {
                    "id": requirement.id,
                    "title": requirement.title,
                    "legal_category": requirement.legal_category,
                    "description": requirement.description,
                    "required_experience": requirement.required_experience,
                    "experience_range": requirement.experience_range,
                    "location": requirement.location,
                    "budget": requirement.budget,
                    "hiring_type": requirement.hiring_type,
                    "status": requirement.status,
                    "created_at": requirement.created_at
                }
            },
            status=status.HTTP_201_CREATED
        )


class LawyerApplicationView(APIView):

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    # LAWYER: Submit an application.
    def post(self, request):

        user = request.user

        if user.role != 'LAWYER':
            return Response(
                {"error": "Only lawyers can apply for requirements."},
                status=status.HTTP_403_FORBIDDEN
            )

        requirement_id = request.data.get('requirement_id')
        cover_message = request.data.get(
            'cover_message', ''
        ).strip()

        if not requirement_id:
            return Response(
                {"error": "Requirement ID is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not cover_message:
            return Response(
                {"error": "Please provide a cover message."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            requirement = HiringRequirement.objects.get(
                id=requirement_id,
                status='OPEN'
            )

        except HiringRequirement.DoesNotExist:
            return Response(
                {"error": "Requirement not found or no longer open."},
                status=status.HTTP_404_NOT_FOUND
            )

        if LawyerApplication.objects.filter(
            requirement=requirement,
            lawyer=user
        ).exists():
            return Response(
                {"error": "You have already applied for this requirement."},
                status=status.HTTP_400_BAD_REQUEST
            )

        application = LawyerApplication.objects.create(
            requirement=requirement,
            lawyer=user,
            cover_message=cover_message
        )

        return Response(
            {
                "message": "Application submitted successfully.",
                "application": {
                    "id": application.id,
                    "requirement_id": requirement.id,
                    "requirement_title": requirement.title,
                    "status": application.status,
                    "created_at": application.created_at
                }
            },
            status=status.HTTP_201_CREATED
        )

    # LAWYER: View own applications.
    # INSTITUTION: View applications for its own requirements.
    def get(self, request):

        user = request.user

        if user.role == 'LAWYER':

            applications = LawyerApplication.objects.filter(
                lawyer=user
            ).select_related(
                'requirement',
                'requirement__institution'
            ).order_by('-created_at')

        elif user.role == 'INSTITUTION':

            applications = LawyerApplication.objects.filter(
                requirement__institution=user
            ).select_related(
                'lawyer',
                'requirement',
                'requirement__institution',
                'lawyer__lawyer_profile'
            ).order_by('-created_at')

        else:
            return Response(
                {"error": "Access denied."},
                status=status.HTTP_403_FORBIDDEN
            )

        data = []

        for application in applications:

            item = {
                "id": application.id,
                "requirement_id": application.requirement.id,
                "requirement_title": application.requirement.title,
                "institution_name": get_institution_name(
                    application.requirement.institution
                ),
                "cover_message": application.cover_message,
                "status": application.status,
                "created_at": application.created_at,
            }

            if user.role == 'INSTITUTION':
                item["lawyer"] = get_lawyer_details(
                    application.lawyer
                )

            data.append(item)

        return Response(data, status=status.HTTP_200_OK)

    # INSTITUTION: Accept or reject an application.
    def patch(self, request, pk=None):

        user = request.user

        if user.role != 'INSTITUTION':
            return Response(
                {"error": "Only institutions can update applications."},
                status=status.HTTP_403_FORBIDDEN
            )

        if pk is None:
            return Response(
                {"error": "Application ID is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        application = get_object_or_404(
            LawyerApplication.objects.select_related(
                'requirement'
            ),
            pk=pk,
            requirement__institution=user
        )

        new_status = request.data.get('status', '').upper()

        if new_status not in ['ACCEPTED', 'REJECTED']:
            return Response(
                {
                    "error": "Status must be ACCEPTED or REJECTED."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if application.status != 'PENDING':
            return Response(
                {
                    "error": "This application has already been reviewed."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        application.status = new_status
        application.save(update_fields=['status', 'updated_at'])

        return Response(
            {
                "message": (
                    "Application " + new_status.lower() + " successfully."
                ),
                "application": {
                    "id": application.id,
                    "status": application.status
                }
            },
            status=status.HTTP_200_OK
        )
