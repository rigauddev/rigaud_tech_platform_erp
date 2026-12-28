# Demo Environment & Scenario Engine

DOC-003 cria o ambiente oficial de demonstração, homologação e cenários da Rigaud Tech Platform ERP.

O objetivo é permitir que qualquer pessoa suba a stack e carregue dados realistas sem cadastrar tudo manualmente.

## Comandos

Subir a stack:

```bash
make up
```

Aplicar todo o ambiente demo:

```bash
make demo
```

Aplicar datasets separados:

```bash
make demo-platform
make demo-users
make demo-restaurant
make demo-retail
make demo-support
make demo-scenarios
make demo-all
```

O seed de suporte é opt-in e não faz parte de `make demo-all`, pois depende
de `SUPPORT_SERVICE_TENANT_ID` apontando para a Company `rigaud-platform`
ativa. Configure o UUID no ambiente do backend antes de executar
`make demo-support`; a configuração ausente ou inválida interrompe o comando.

Resetar apenas tenants operacionais de demonstração:

```bash
make demo-reset
```

Aliases operacionais:

```bash
make restaurant
make retail
make scenarios
make reset-demo
```

Playground completo:

```bash
make playground
```

Esse comando sobe Docker, aplica migrations, instala dados demo, consulta cenários e tenta abrir Flutter, Swagger e documentação no navegador local.

Scripts equivalentes:

- `scripts/demo.py`
- `scripts/demo_reset.py`
- `scripts/demo_users.py`
- `scripts/demo_restaurant.py`
- `scripts/demo_store.py`
- `scripts/demo_scenarios.py`

`make demo-reset` remove `sabor-da-serra` e `moda-center`, mas preserva o tenant `rigaud-platform`.

O alvo `make test` executa o reset dos tenants operacionais demo antes do pytest. Isso evita que dados persistentes de demonstração interfiram nas fixtures de integração.

## Demo API

Endpoints disponíveis somente em `local`, `development` e `test`:

- `GET /api/v1/demo/status`
- `GET /api/v1/demo/install`
- `GET /api/v1/demo/reset`
- `GET /api/v1/demo/scenarios`

Em produção, esses endpoints retornam `DEMO_NOT_AVAILABLE`.

## Demo Dashboard

O Flutter possui a rota `/demo`, exibida no menu somente fora de produção.

Na DOC-003, ela permite visualizar status, instalar dados demo, atualizar o status e resetar os tenants operacionais demo.

## Dados Criados

Platform:

- tenant `rigaud-platform`;
- administrador da plataforma;
- contas de suporte, financeiro e comercial.

Suporte (aplicado separadamente por `make demo-support`):

- atendente `suporte@rigaudtech.com`, com papel explicito `support_agent`;
- conta empresarial do Restaurante Sabor da Serra, com `admin@demo.local`
  como administrador e `gerente@demo.local` como solicitante;
- conta individual `cliente.suporte@demo.local`;
- chamados de ERP e reparo de equipamento, mensagens, diagnóstico, orçamento,
  metas de primeira resposta e horário de atendimento.

O seed não atribui papel de suporte a `platform@rigaudtech.com`; a ativação
explícita do primeiro líder continua sendo uma ação separada.

Restaurante:

- empresa `Restaurante Sabor da Serra`;
- filiais `Matriz`, `Delivery` e `Food Truck`;
- usuários demo para admin, gerente, caixa, garçons, cozinha, estoque e financeiro;
- categorias `Bebidas`, `Entradas`, `Pratos`, `Sobremesas` e `Promocoes`;
- depósitos `Deposito Principal`, `Camara Fria`, `Bar`, `Cozinha`, `Expedicao Delivery` e `Estoque Food Truck`;
- zonas `Recebimento`, `Almoxarifado`, `Camara Fria`, `Producao` e `Expedicao`;
- localizações `REC-A01`, `ALM-A01`, `CAM-001`, `COZ-PREP` e `EXP-RET`;
- 50 produtos demo.

Loja:

- empresa `Moda Center`;
- filiais `Shopping` e `Centro`;
- usuários demo para admin, gerente, vendedor, caixa e estoque;
- categorias `Calcados`, `Roupas`, `Bolsas` e `Acessorios`;
- depósitos `Estoque`, `Vitrine`, `Reserva` e `Estoque Centro`;
- zonas `Recebimento`, `Vitrine`, `Reserva` e `Expedicao`;
- localizações `REC-A01`, `VIT-001`, `RES-A01` e `EXP-A01`;
- 80 produtos demo.

## Limite Da DOC-003

Esta task não cria funcionalidades comerciais novas.

Como os módulos de mesas, clientes, pedidos, QR Code, delivery, caixa e vendas ainda não existem no `develop`, os cenários operacionais completos ficam documentados em `docs/demo/scenario-engine.md` para implementação incremental nas próximas tasks.

## Princípio

Tudo que for desenvolvido deve ser demonstrável.

Cada Task que criar ou ampliar um módulo deve, ao final, atualizar o seed
compartilhado com os dados necessários para demonstrar os fluxos entregues.
Os seeds devem ser idempotentes, respeitar tenant/filial e criar as personas
com papéis necessários, sem duplicar identidades ERP por módulo sem motivo.
Inclua cenários e testes e mantenha na Academy o fluxograma de navegação,
inventário e descrição das telas. Integração com o Demo Dashboard é avaliada
quando aplicável.
