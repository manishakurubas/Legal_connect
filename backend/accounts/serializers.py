

from django.db import transaction
from rest_framework import serializers

from .models import (
    User,
    LawyerProfile,
    InstitutionProfile,
    ConsultationRequest
)


class BaseRegistrationSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=15)
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    def validate_email(self, value):
        value = value.lower()

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        return value


class ClientRegistrationSerializer(BaseRegistrationSerializer):

    @transaction.atomic
    def create(self, validated_data):
        full_name = validated_data.pop('full_name')
        password = validated_data.pop('password')
        email = validated_data['email']

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=full_name,
            phone=validated_data['phone'],
            role='CLIENT'
        )

        return user


class LawyerRegistrationSerializer(BaseRegistrationSerializer):
    gender = serializers.ChoiceField(
        choices=LawyerProfile.GENDER_CHOICES
    )
    bar_council_number = serializers.CharField(max_length=100)
    state_bar_council = serializers.CharField(max_length=100)
    qualifications = serializers.CharField()
    experience = serializers.IntegerField(min_value=0)
    specialization = serializers.CharField(max_length=100)
    location = serializers.CharField(max_length=150)
    consultation_fee = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0
    )
    languages = serializers.CharField(max_length=200)

    @transaction.atomic
    def create(self, validated_data):
        profile_data = {
            key: validated_data.pop(key)
            for key in [
                'gender',
                'bar_council_number',
                'state_bar_council',
                'qualifications',
                'experience',
                'specialization',
                'location',
                'consultation_fee',
                'languages'
            ]
        }

        full_name = validated_data.pop('full_name')
        password = validated_data.pop('password')
        email = validated_data['email']

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=full_name,
            phone=validated_data['phone'],
            role='LAWYER',
            is_verified=False
        )

        LawyerProfile.objects.create(
            user=user,
            **profile_data
        )

        return user


class InstitutionRegistrationSerializer(BaseRegistrationSerializer):
    institution_name = serializers.CharField(max_length=200)
    contact_person = serializers.CharField(max_length=150)
    institution_type = serializers.CharField(max_length=100)

    @transaction.atomic
    def create(self, validated_data):
        institution_data = {
            key: validated_data.pop(key)
            for key in [
                'institution_name',
                'contact_person',
                'institution_type'
            ]
        }

        full_name = validated_data.pop('full_name')
        password = validated_data.pop('password')
        email = validated_data['email']

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=full_name,
            phone=validated_data['phone'],
            role='INSTITUTION'
        )

        InstitutionProfile.objects.create(
            user=user,
            **institution_data
        )

        return user


class ConsultationRequestSerializer(serializers.ModelSerializer):

    class Meta:
        model = ConsultationRequest
        fields = [
            'id',
            'client',
            'lawyer',
            'legal_concern',
            'predicted_category',
            'status',
            'created_at',
            'updated_at'
        ]

        read_only_fields = [
            'id',
            'client',
            'status',
            'created_at',
            'updated_at'
        ]


class LawyerProfileSerializer(serializers.ModelSerializer):
    lawyer_name = serializers.CharField(
        source='user.first_name',
        read_only=True
    )

    profile_picture_url = serializers.SerializerMethodField()

    class Meta:
        model = LawyerProfile
        fields = [
            'id',
            'lawyer_name',
            'gender',
            'profile_picture',
            'profile_picture_url',
            'bar_council_number',
            'state_bar_council',
            'qualifications',
            'experience',
            'specialization',
            'location',
            'consultation_fee',
            'languages',
            'verification_status'
        ]

        read_only_fields = [
            'id',
            'lawyer_name',
            'profile_picture_url',
            'verification_status'
        ]

    def get_profile_picture_url(self, obj):
        request = self.context.get('request')

        if obj.profile_picture:
            image_url = obj.profile_picture.url

            if request:
                return request.build_absolute_uri(image_url)

            return image_url

        return None
