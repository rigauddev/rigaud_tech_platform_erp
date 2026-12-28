# CRM-007 — Canais oficiais Meta

Esta entrega prepara a fundação backend para WhatsApp Business Platform e Instagram Messaging, sem declarar uma integração ativa. Cada empresa possui credenciais isoladas, armazenadas cifradas no backend; nenhum token é retornado à API ou enviado ao Flutter.

## Segurança e ciclo de vida

- `POST /api/v1/crm/meta/channels` registra ou atualiza uma conta `WHATSAPP` ou `INSTAGRAM`.
- O canal é criado como `PENDING` e `is_active=false`. A ativação real exige credenciais válidas, permissões aprovadas na Meta e um teste autorizado; não é feita automaticamente por esta task.
- `GET /api/v1/crm/meta/channels` retorna somente metadados operacionais.
- `GET /api/v1/crm/meta/webhooks/{provider}` valida `hub.verify_token`.
- `POST /api/v1/crm/meta/webhooks/{provider}` valida `X-Hub-Signature-256`, persiste o payload e deduplica por empresa/provedor/evento.

Eventos recebidos ficam em `crm_meta_webhook_events` com `RECEIVED`, `FAILED` ou `PROCESSED` como estados previstos. A transformação em mensagens/conversas e o dispatcher de reprocessamento serão entregas posteriores; esta task não chama a API externa nem envia mensagens.

## Configuração Meta

Configurar no painel da Meta, por ambiente, a URL HTTPS do webhook e o mesmo `verify_token` usado na API. O App Secret, Access Token e Verify Token são dados sensíveis e devem ser fornecidos por secret manager ou variável segura; nunca devem ser commitados ou logados.

O Graph API é versionado e o padrão configurável nesta entrega é `v27.0` (revisar antes de cada ativação). A aplicação deve confirmar permissões, acesso avançado, modo Live, revisão do app e validade da conta antes de ativar o canal.

Referências oficiais:

- [Versionamento do Graph API](https://developers.facebook.com/docs/graph-api/guides/versioning/)
- [Webhooks — assinatura SHA-256](https://developers.facebook.com/docs/graph-api/webhooks/getting-started)
- [Webhooks para Instagram](https://developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-instagram)
- [Instagram Messaging](https://developers.facebook.com/documentation/business-messaging/instagram-messaging)
