
from django.urls import path

from .views import (
    ClientRegisterView,
    LawyerRegisterView,
    InstitutionRegisterView,
    ClientLoginView,
    LawyerLoginView,
    InstitutionLoginView,
    LawyerProfileView,
    ConsultationRequestView,
    AdminLoginView,
    LawyerVerificationView,
    ApprovedLawyersView
)

from .institution_views import InstitutionProfileView

from .hiring_views import (
    HiringRequirementView,
    LawyerApplicationView
)


urlpatterns = [

    # Registration
    path('register/client/', ClientRegisterView.as_view(), name='client-register'),
    path('register/lawyer/', LawyerRegisterView.as_view(), name='lawyer-register'),
    path('register/institution/', InstitutionRegisterView.as_view(), name='institution-register'),

    # Login
    path('login/client/', ClientLoginView.as_view(), name='client-login'),
    path('login/lawyer/', LawyerLoginView.as_view(), name='lawyer-login'),
    path('login/admin/', AdminLoginView.as_view(), name='admin-login'),
    path('login/institution/', InstitutionLoginView.as_view(), name='institution-login'),

    # Client consultation requests
    path('consultation-requests/', ConsultationRequestView.as_view(), name='consultation-requests'),
    path('consultation-requests/<int:pk>/', ConsultationRequestView.as_view(), name='consultation-request-update'),

    # Lawyer profile
    path('lawyer/profile/', LawyerProfileView.as_view(), name='lawyer-profile'),

    # Institution profile
    path('institution/profile/', InstitutionProfileView.as_view(), name='institution-profile'),

    # Institution hiring requirements
    path('hiring-requirements/', HiringRequirementView.as_view(), name='hiring-requirements'),

    # Lawyer applications: submit and view
    path('lawyer-applications/', LawyerApplicationView.as_view(), name='lawyer-applications'),

    # Institution: accept or reject an application
    path(
        'lawyer-applications/<int:pk>/',
        LawyerApplicationView.as_view(),
        name='lawyer-application-update'
    ),

    # Admin lawyer verification
    path('admin/lawyers/', LawyerVerificationView.as_view(), name='admin-lawyer-list'),
    path('admin/lawyers/<int:lawyer_id>/', LawyerVerificationView.as_view(), name='admin-lawyer-verification'),

    # Approved lawyers
    path('approved-lawyers/', ApprovedLawyersView.as_view(), name='approved-lawyers'),
]
