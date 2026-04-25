from django.test import TestCase, Client
from django.urls import reverse

class RSUSystemTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_paginas_principais_carregam_com_sucesso(self):
        response_home = self.client.get(reverse('home'))
        response_mapa = self.client.get(reverse('mapa'))

        self.assertEqual(response_home.status_code, 200)
        self.assertEqual(response_mapa.status_code, 200)
        self.assertTemplateUsed(response_home, 'core/home.html')

    def test_api_status_banco_incompleto_cai_na_excecao_500(self):

        response = self.client.get('/api/status/Qualquer Bairro/')
        
        self.assertEqual(response.status_code, 500)
        
        dados_resposta = response.json()
        self.assertIn("erro", dados_resposta)
        self.assertTrue("Falha no Banco de Dados" in dados_resposta["erro"])