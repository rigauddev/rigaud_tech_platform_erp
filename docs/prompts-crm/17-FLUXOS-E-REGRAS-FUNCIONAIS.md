# Fluxos e regras funcionais do CRM

## 1. Entrada de lead

1. Usuário cria lead manualmente ou sistema recebe lead de uma fonte autorizada.
2. Backend valida dados e empresa.
3. Sistema verifica possíveis duplicidades conforme política.
4. Lead é salvo e atribuído.
5. Histórico registra origem e criação.
6. Lead aparece na lista e no dashboard.

## 2. Conversão de lead

1. Usuário solicita conversão.
2. Backend verifica permissão e dados obrigatórios.
3. Sistema procura cliente existente por identificadores confiáveis.
4. Se houver cliente correspondente, oferece associação.
5. Se não houver, utiliza o fluxo oficial de criação de cliente do ERP.
6. Lead mantém histórico e referência ao cliente.
7. Não duplicar cliente.

## 3. Oportunidade

1. Criar oportunidade vinculada a lead e/ou cliente.
2. Selecionar funil e etapa válidos.
3. Atribuir responsável.
4. Registrar atividades.
5. Ao mover etapa, validar transição e registrar histórico.
6. Ao marcar ganha/perdida, validar dados obrigatórios e atualizar indicadores.

## 4. Mensagem recebida

1. Provedor chama webhook.
2. Backend valida assinatura e conta de destino.
3. Registra evento e verifica duplicidade.
4. Normaliza contato e mensagem.
5. Localiza ou cria contato externo e conversa.
6. Associa cliente somente se correspondência for confiável.
7. Persiste mensagem.
8. Atualiza caixa de entrada e notificações.
9. Executa classificação ou envia para triagem.

## 5. Classificação de intenção

Categorias iniciais:
- vendas;
- suporte técnico;
- financeiro;
- dúvida geral;
- reclamação;
- outros/não identificado.

A classificação pode ser manual ou sugerida por IA. Se a confiança for baixa, não executar ação automática irreversível.

## 6. Criação de chamado

1. Mensagem/conversa classificada como suporte.
2. Verificar cliente e dados necessários.
3. Consultar chamados abertos relacionados.
4. Se houver correspondência clara, anexar interação ao chamado existente.
5. Caso contrário, chamar o serviço oficial de criação do suporte.
6. Registrar origem, conversa e mensagem que motivou o chamado.
7. Notificar fila/responsável.
8. Mostrar protocolo na conversa.

Não criar chamado para mensagens de saudação, vendas ou dúvidas não classificadas como suporte.

## 7. Resposta ao cliente

1. Atendente compõe resposta.
2. Backend valida autorização, canal e política de envio.
3. Envia pelo conector oficial.
4. Armazena ID e status do provedor.
5. Interface mostra enviado/entregue/falhou conforme retorno real.
6. Falhas ficam disponíveis para reprocessamento seguro.

## 8. Nota interna

- Nota é visível somente a usuários autorizados do ERP.
- Não é enviada ao WhatsApp ou Instagram.
- Interface diferencia nota de mensagem externa.
- API deve ter operação e autorização próprias.

## 9. Atribuição

- Conversa pode ficar em fila ou atribuída.
- Transferências registram origem, destino, usuário, data e motivo quando aplicável.
- Usuário só pode atribuir conforme suas permissões.
- Notificações não devem revelar conteúdo a usuários sem acesso.

## 10. Encerramento e reabertura

- Encerrar conversa não necessariamente encerra chamado, salvo regra explícita.
- Resolver chamado não deve apagar conversa.
- Nova mensagem pode reabrir conversa conforme configuração.
- Reabertura de chamado segue regras do módulo de suporte.
- Histórico permanece disponível conforme retenção e permissões.

## 11. Concorrência e confiabilidade

- Webhooks podem chegar repetidos ou fora de ordem.
- Usar IDs externos, idempotência e timestamps.
- Operações críticas devem ser transacionais.
- Evitar criação duplicada de ticket em eventos concorrentes.
- Registrar falhas e permitir reprocessamento com controle.
