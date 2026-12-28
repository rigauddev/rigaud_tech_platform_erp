# Prompt 08 — Backend: integração CRM com suporte do ERP

Integre conversas do CRM ao módulo de suporte existente/em desenvolvimento.

## Fluxo

1. Receber e persistir mensagem.
2. Identificar empresa, canal, contato e conversa.
3. Associar cliente quando houver correspondência segura.
4. Classificar intenção: suporte, vendas, financeiro, dúvida ou outro.
5. Se for suporte, procurar chamado aberto relacionado.
6. Se existir chamado compatível, anexar a interação ao chamado.
7. Caso contrário, criar chamado usando o serviço oficial do módulo de suporte.
8. Definir departamento, prioridade e responsável conforme regras configuradas.
9. Registrar origem e conversa de origem.
10. Notificar equipe e atualizar a caixa de entrada.

## Regras importantes

- Não criar chamado para toda mensagem.
- Classificação automática deve admitir revisão humana.
- Não associar automaticamente contatos ambíguos a clientes.
- Evitar chamados duplicados.
- Não juntar assuntos diferentes apenas por serem do mesmo cliente.
- Mensagem pública e nota interna devem permanecer distintas.
- Preservar histórico e trilha de auditoria.
- Respeitar permissões e empresa.
- Não duplicar tabela ou regra de chamados que já exista no ERP.

## Integração

Inspecione o módulo de suporte real. Reutilize seu serviço de criação, status, departamentos e SLA. Se a interface interna não existir, proponha um contrato mínimo antes de criar duplicação.

## Testes

- mensagem comercial não abre chamado;
- mensagem de suporte abre chamado;
- mensagem seguinte atualiza chamado compatível;
- assunto diferente não é unido indevidamente;
- contato não identificado vai para triagem;
- webhook repetido não duplica chamado;
- falha de criação pode ser reprocessada;
- usuário não autorizado não acessa chamado.

Entregue implementação, testes e documentação de ponta a ponta.
