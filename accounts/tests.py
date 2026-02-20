from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class SignupViewTests(TestCase):
    def test_signup_get(self):
        response = self.client.get(reverse("signup"))
        self.assertEqual(response.status_code, 200)

    def test_signup_post_crea_usuario(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "nuevo_usuario",
                "password1": "PassSegura12345",
                "password2": "PassSegura12345",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="nuevo_usuario").exists())
