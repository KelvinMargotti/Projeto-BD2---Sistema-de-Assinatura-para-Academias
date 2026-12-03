"""Definição das tabelas que o CRUD sabe manipular.

A tela é montada automaticamente a partir destas definições. Para trocar a
tabela do CRUD, basta mudar TABELA_ATIVA no final deste arquivo (ou criar uma
nova definição seguindo o mesmo modelo).

Tipos de campo disponíveis:
  texto        -> caixa de texto de uma linha
  texto_longo  -> caixa de texto com várias linhas
  inteiro      -> número inteiro
  decimal      -> número com vírgula (aceita 99,90 ou 99.90)
  data         -> data no formato dd/mm/aaaa
  opcoes       -> lista de seleção (dicionário valor_no_banco -> texto_na_tela)
  booleano     -> caixa de marcação (bit no banco)
"""
from dataclasses import dataclass, field


@dataclass
class Campo:
    nome: str                    # nome da coluna no banco
    rotulo: str                  # texto exibido na tela
    tipo: str = "texto"
    obrigatorio: bool = True
    tamanho: int | None = None   # máximo de caracteres (varchar/char)
    minimo: float | None = None  # menor valor aceito (inteiro/decimal)
    maximo: float | None = None  # maior valor aceito (inteiro/decimal)
    opcoes: dict | None = None   # para tipo "opcoes"
    padrao: object = None        # valor inicial ao clicar em "Novo"
    na_grade: bool = True        # aparece na listagem?
    largura_grade: int = 120


@dataclass
class Tabela:
    nome: str                    # nome da tabela no banco
    titulo: str                  # título exibido na janela
    chave: str                   # coluna da PK (IDENTITY)
    campos: list[Campo]
    ordem: str = ""              # ORDER BY da listagem
    # mensagens amigáveis para erros de constraint (nome da constraint -> texto)
    mensagens: dict = field(default_factory=dict)


PLANO = Tabela(
    nome="plano",
    titulo="Planos de Assinatura",
    chave="cd_plano",
    ordem="nm_plano",
    campos=[
        Campo("nm_plano", "Nome do plano", tamanho=50, largura_grade=190),
        Campo("vl_mensal", "Valor mensal (R$)", "decimal", minimo=0.01, maximo=99999.99, largura_grade=110),
        Campo("vl_taxa_matricula", "Taxa de matrícula (R$)", "decimal", minimo=0, maximo=99999.99, padrao="0,00", largura_grade=130),
        Campo("qt_duracao_meses", "Duração", "opcoes",
              opcoes={1: "1 mês (Mensal)", 3: "3 meses (Trimestral)", 6: "6 meses (Semestral)", 12: "12 meses (Anual)"},
              padrao=1, largura_grade=140),
        Campo("st_plano", "Disponível para venda", "booleano", padrao=True, largura_grade=150),
        Campo("ds_plano", "Descrição", "texto_longo", obrigatorio=False, tamanho=500, na_grade=False),
    ],
    mensagens={
        "uq_plano_nome": "Já existe um plano com esse nome.",
        "ck_plano_vl_mensal": "O valor mensal precisa ser maior que zero.",
        "ck_plano_taxa": "A taxa de matrícula não pode ser negativa.",
        "ck_plano_duracao": "A duração precisa ser 1, 3, 6 ou 12 meses.",
        "fk_assinatura_plano": "Este plano já possui assinaturas e não pode ser excluído.\n"
                               "Sugestão: desmarque \"Disponível para venda\" para inativá-lo.",
    },
)

# Exemplo de outra tabela já pronta, caso o professor escolha equipamento.
EQUIPAMENTO = Tabela(
    nome="equipamento",
    titulo="Equipamentos",
    chave="cd_equipamento",
    ordem="cd_patrimonio",
    campos=[
        Campo("cd_patrimonio", "Patrimônio", tamanho=20, largura_grade=110),
        Campo("nm_equipamento", "Equipamento", tamanho=100, largura_grade=230),
        Campo("dt_aquisicao", "Data de aquisição", "data", largura_grade=110),
        Campo("vl_aquisicao", "Valor de aquisição (R$)", "decimal", minimo=0, maximo=9999999.99, largura_grade=140),
        Campo("st_equipamento", "Situação", "opcoes",
              opcoes={"D": "Disponível", "M": "Em manutenção", "X": "Desativado"}, padrao="D", largura_grade=120),
    ],
    mensagens={
        "uq_equipamento_patrimonio": "Já existe um equipamento com esse número de patrimônio.",
        "fk_exercicio_equipamento": "Este equipamento está vinculado a exercícios e não pode ser excluído.\n"
                                    "Sugestão: altere a situação para \"Desativado\".",
        "fk_manutencao_equipamento": "Este equipamento possui histórico de manutenção e não pode ser excluído.\n"
                                     "Sugestão: altere a situação para \"Desativado\".",
    },
)

# >>> Tabela usada pelo CRUD. Troque aqui para mudar a tela. <<<
TABELA_ATIVA = PLANO
