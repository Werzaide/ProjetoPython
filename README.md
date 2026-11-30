# ProjetoPython — Previsão meteorológica por RFID

Projeto académico de Programação Aplicada que combina identificação de utilizadores por RFID com a consulta de previsões meteorológicas do IPMA. A interface de desktop apresenta informação meteorológica da cidade associada ao utilizador.

## Funcionalidades

- Identificação através de um código RFID introduzido no campo de texto (ou leitor que emule o teclado).
- Registo e atualização de utilizadores e da respetiva cidade.
- Consulta da temperatura mínima, máxima e probabilidade de precipitação.
- Atualização das previsões guardadas na base de dados.
- Suporte para Aveiro, Porto, Faro e Lisboa.

## Tecnologias

Python · Tkinter · SQLAlchemy · SQLite · Requests · API pública do IPMA

## Instalação

Requer Python 3 com Tkinter e ligação à internet para consultar o IPMA.

```powershell
git clone https://github.com/Werzaide/ProjetoPython.git
cd ProjetoPython
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Executar

A partir da raiz:

```powershell
.\.venv\Scripts\python.exe -m src.weather_app
```

A base de dados `database.db` é criada localmente, se não existir. Adiciona um utilizador com um código numérico e uma das cidades suportadas; depois introduz esse código e consulta a previsão.

O ficheiro SQLite não é incluído no repositório, para não distribuir dados de utilizadores. **Se já utilizavas uma cópia anterior, guarda uma cópia da base de dados fora do repositório antes de atualizar e repõe-a na raiz.**

## Estrutura

```text
ProjetoPython/
├── src/
│   ├── __init__.py
│   └── weather_app.py
├── tests/
│   └── test_database.py
├── docs/
│   ├── diagrams/
│   └── reports/
├── archive/
│   └── prototypes/
├── requirements.txt
├── .gitignore
└── README.md
```

A aplicação principal corresponde à versão orientada a objetos. Os protótipos e as tentativas iniciais de testes estão preservados em `archive/prototypes/`, como registo da evolução académica. Os diagramas e relatórios originais encontram-se em `docs/`.

## Testes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Os testes da base de dados utilizam ficheiros temporários e dados fictícios, sem abrir a interface gráfica ou consultar a API.

## Documentação académica

- [Diagrama inicial](docs/diagrams/Diagram.drawio.png)
- [Diagrama final](docs/diagrams/Diagramfinal.drawio.png)
- [Relatórios de desenvolvimento](docs/reports/)

## Limitações

Este projeto académico demonstra a integração de bases de dados, interfaces gráficas e APIs. A identificação por código RFID não constitui um sistema de autenticação robusto e não deve ser utilizada como controlo de acesso de produção.
