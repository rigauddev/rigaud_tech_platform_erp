# Contas Demo

Todas as contas criadas pela DOC-003 usam a senha:

```text
123456
```

As contas são agrupadas por tenant e persona para facilitar testes de módulo.
No ERP, a identidade do usuário continua vinculada a uma única empresa e
filial ativa; o acesso a módulos deve ser controlado por papéis/permissões, não
por cópias da mesma identidade.

## Ferramentas Locais

### PgAdmin

Login da interface PgAdmin local:

- URL: `http://localhost:5050`
- Email: `admin@rigaud.tech`
- Senha: `admin`

Para registrar uma conexão ao PostgreSQL pela interface PgAdmin:

- Host: `postgres`
- Porta: `5432`
- Banco: `rigaud_erp`
- Usuário: `rigaud`
- Senha: `rigaud`

Essas credenciais são somente para desenvolvimento local e vêm de
`.env.example`. Nunca reutilize os valores padrão em ambientes compartilhados
ou de produção.

## Platform

Tenant:

```text
rigaud-platform
```

Contas:

- `platform@rigaudtech.com`
- `suporte@rigaudtech.com`
- `financeiro@rigaudtech.com`
- `comercial@rigaudtech.com`

## Restaurante

Tenant:

```text
sabor-da-serra
```

Contas:

- `admin@demo.local`
- `gerente@demo.local`
- `caixa@demo.local`
- `garcom1@demo.local`
- `garcom2@demo.local`
- `garcom3@demo.local`
- `cozinha@demo.local`
- `estoque@demo.local`
- `financeiro@demo.local`

## Loja

Tenant:

```text
moda-center
```

Contas:

- `admin@modacenter.demo`
- `gerente@modacenter.demo`
- `vendedor@demo.local`
- `caixa@modacenter.demo`
- `estoque@modacenter.demo`

## Suporte

Execute `make demo-support` depois de configurar `SUPPORT_SERVICE_TENANT_ID`
com o UUID da Company `rigaud-platform` ativa.

- Atendente Rigaud: `suporte@rigaudtech.com`
- Administrador da conta empresarial: `admin@demo.local`
- Solicitante da conta empresarial: `gerente@demo.local`
- Cliente individual: `cliente.suporte@demo.local` (login pelo portal individual)

Todas usam a senha demo `123456`. O seed não concede papel de suporte ao
administrador da plataforma.

Para testar um novo cadastro individual, abra `/support/services`, escolha um
serviço e conclua o cadastro com email verificado. Em desenvolvimento, consulte
o código de seis dígitos na caixa de entrada do Mailpit em `http://localhost:8025`.
Cadastros empresariais não são públicos: um administrador concede acesso a um
usuário ERP ativo da própria empresa pelo portal empresarial.
