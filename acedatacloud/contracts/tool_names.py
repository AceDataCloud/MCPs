"""Compatibility for public tool names that collide or contain invalid characters in MCP hosts."""

# VS Code prepends the server ID before applying its 64-character tool ID limit.
# Retain the old call names without advertising both versions of the same operation.
LEGACY_TOOL_NAMES = {
    "acedatacloud_create_distribution_statuses_update_level": "acedatacloud_update_distribution_level",
    "acedatacloud_create_distribution_statuses_update_reward": "acedatacloud_update_distribution_reward",
    "acedatacloud_create_recharge_cards_allocations_claim": "acedatacloud_claim_recharge_card_allocation",
    "acedatacloud_create_recharge_cards_allocations_close": "acedatacloud_close_recharge_card_allocation",
    "acedatacloud_create_x402_payment_authorization_confirm": "acedatacloud_x402_confirm_payment_authorization",
    "acedatacloud_create_x402_payment_authorization_disable": "acedatacloud_x402_disable_payment_authorization",
    "acedatacloud_create_x402_payment_authorization_enable": "acedatacloud_x402_enable_payment_authorization",
    "acedatacloud_create_x402_payment_authorization_revoke_confirm": "acedatacloud_x402_confirm_authorization_revocation",
    "acedatacloud_create_x402_payment_authorization_revoke_setup": "acedatacloud_x402_setup_authorization_revocation",
    "acedatacloud_create_x402_payment_authorization_setup": "acedatacloud_x402_setup_payment_authorization",
    "acedatacloud_get_documents_openapi.json": "acedatacloud_get_document_openapi_spec",
}
