from django.test import TestCase
from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import VisitaTecnica, DadosFicticiosEscola
from datetime import date
from django.urls import reverse


# Testes para a camada de Modelos (models.py)
class VisitaTecnicaModelTest(TestCase):
    """Testes para o modelo VisitaTecnica."""

    def test_criacao_e_atributos(self):
        """Verifica se o modelo VisitaTecnica é criado corretamente."""
        # Criação do objeto de teste
        visita = VisitaTecnica.objects.create(
            escola='Escola de Teste do Modelo',
            data_visita=date(2025, 12, 1),
            tecnico_gre='Tecn_Modelo',
            servidor_escola='Servidor_Modelo',
            demanda='Demanda de infraestrutura',
            observacao='Tudo ok.',
            encaminhamento=None # Campo opcional
        )
        
        # 1. Verificação se o objeto existe no banco
        self.assertTrue(VisitaTecnica.objects.filter(escola='Escola de Teste do Modelo').exists())
        
        # 2. Verificação de valores
        self.assertEqual(visita.tecnico_gre, 'Tecn_Modelo')
        
        # 3. Verificação do método de representação (se está conforme esperado)
        esperado_str = "Visita em Escola de Teste do Modelo (2025-12-01)"
        self.assertEqual(str(visita), esperado_str)

    def test_encaminhamento_opcional(self):
        """Verifica se o campo 'encaminhamento' pode ser deixado em branco/nulo."""
        visita = VisitaTecnica.objects.create(
            escola='Escola Sem Encaminhamento',
            data_visita=date(2025, 1, 1),
            tecnico_gre='Tec1',
            servidor_escola='Serv1',
            demanda='D1',
            # Não preenchemos encaminhamento
        )
        # O campo deve ser None
        self.assertIsNone(visita.encaminhamento) 
        
        # Testando se um valor vazio ('') também é aceito
        visita_vazia = VisitaTecnica.objects.create(
            escola='Escola Com Encaminhamento Vazio',
            data_visita=date(2025, 1, 2),
            tecnico_gre='Tec2',
            servidor_escola='Serv2',
            demanda='D2',
            encaminhamento=''
        )
        self.assertEqual(visita_vazia.encaminhamento, '')
 
class DashboardViewTest(TestCase):
    """Testes para a lógica da main_dashboard_view."""

    # Este é um método de configuração que roda UMA VEZ antes de todos os testes da classe.
    @classmethod
    def setUpTestData(cls):
        # Criação dos dados de setup (usuário, escolas, visitas)
        cls.user = User.objects.create_user(username='tester', password='password123')
        
        DadosFicticiosEscola.objects.create(escola='Escola A')
        DadosFicticiosEscola.objects.create(escola='Escola B')
        
        VisitaTecnica.objects.create(escola='Escola A', data_visita=date(2025, 1, 1), 
                                     tecnico_gre='Tec1', demanda='D1', encaminhamento='Tudo ok.') # Concluída
        VisitaTecnica.objects.create(escola='Escola B', data_visita=date(2025, 1, 2), 
                                     tecnico_gre='Tec2', demanda='D2', encaminhamento='') # Pendente
        VisitaTecnica.objects.create(escola='Escola A', data_visita=date(2025, 1, 3), 
                                     tecnico_gre='Tec1', demanda='D3', encaminhamento=None) # Pendente

    # Este é o primeiro método de teste.
    def test_calculo_metricas_correto(self):
        """Verifica se a view calcula corretamente as métricas do dashboard."""
        
        # O corpo do teste que você destacou
        self.client.login(username='tester', password='password123')
        response = self.client.get(reverse('main_dashboard'))
        self.assertEqual(response.status_code, 200)

        # Validações das métricas
        self.assertEqual(response.context['total_escolas'], 2, 
                             "O cálculo de Total de Escolas falhou.")
        self.assertEqual(response.context['total_visitas'], 3, 
                             "O cálculo de Total de Visitas falhou.")
        self.assertEqual(response.context['relatorios_pendentes'], 2, 
                             "O cálculo de Relatórios Pendentes (vazio/None) falhou.")
        self.assertEqual(response.context['ultima_data_visita'], date(2025, 1, 3), 
                             "A Última Data de Visita está incorreta.")

    # Este é o segundo método de teste.
    def test_acesso_restrito_a_view(self):
        """Verifica se a view impede o acesso de usuários deslogados."""
        
        # O corpo do teste que você destacou
        self.client.logout()
        response = self.client.get(reverse('main_dashboard'))
        
        self.assertEqual(response.status_code, 302) 
        self.assertTrue(response.url.startswith('/login/'))      