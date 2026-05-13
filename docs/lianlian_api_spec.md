# 连连 OpenAPI v2 完整规范

> 来源：https://docs.lianlianglobal.com.cn/api_docs

## 环境

| 环境 | Base URL |
|------|----------|
| SANDBOX | `https://test-global-api.lianlianpay-inc.com/gateway/v2` |
| PROD | `https://api.lianlianglobal.com.cn/gateway/v2` |

## 认证

所有 API 请求需要两个 Header：

```
Authorization: Basic <Base64(client_id:client_secret)>
LLPAY-Signature: t=<unix_timestamp>&v=<RSA-SHA256-Signature>
```

签名内容：`{timestamp}.{request_body}`（GET 请求无 body 时为 `{timestamp}.`）

---

## 所有 API 端点

### OAuth2.0 Token

#### GET /llg-oauth2/token
**Get access token**

Response 200:
```json
{"access_token": "string","refresh_token": "string","expires_in": 0}
```

---

### 账户

#### POST /llg-accounts/account
**创建账户**

Request:
```json
{"email": "string","country_code": "US","entity_type": "CORPORATE","phone_district": "CN","phone": "string","identifier": "string","agreed_to_terms_and_conditions": true,"agreement_id": "string"}
```

Response 200:
```json
{"account_id": "string","email": "string","name": "string","country_code": "US","entity_type": "CORPORATE","phone_district": "CN","phone": "string","status": "INIT","kyc_status": "UNDER_REVIEW","kyc_comments": [{"kyc_comment": "string","kyc_comment_code": "string"}]}
```

---

#### GET /llg-accounts/account
**查询账户信息**

Response 200:
```json
{"account_id": "string","email": "string","name": "string","country_code": "US","entity_type": "CORPORATE","phone_district": "CN","phone": "string","status": "INIT","kyc_status": "UNDER_REVIEW","kyc_comments": [{"kyc_comment": "string","kyc_comment_code": "string"}]}
```

---

#### POST /llg-accounts/relate/account
**创建关联账户**

Request:
```json
{"account_id": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"account_id": "string","email": "string","name": "string","country_code": "US","entity_type": "CORPORATE","phone_district": "CN","phone": "string","identifier": "string","status": "INIT"}
```

---

#### POST /llg-accounts/corporate
**提交企业账户实名认证**

Request:
```json
{"region": "CN","corporate_basic": {"corporate_name": "string","corporate_name_en": "string","phone": "string","email": "string","company_registration_address": {"addr_country": "CN","state": "string","city": "string","district": "string","postal_code": "string","address_line_one": "string","address_line_two": "string","address_proof_type": "BANK_OR_CARD_STATEMENT","attachment": "string","extend_one": "string"},"company_operation_address": {"addr_country": "CN","state": "string","city": "string","district": "string","postal_code": "string","address_line_one": "string","address_line_two": "string","address_proof_type": "BANK_OR_CARD_STATEMENT","attachment": "string","extend_one": "string"},"company_type": "JOINT_STOCK","company_monthly_revenue": "string","annual_income": "string","register_date": "string","website": "string","business_scope": "string","business_category_1": "string","business_category_2": "string","memo": "string","company_doc": [{"company_doc_country": "CN","company_doc_type": "Unified_Social_Credit_ID","company_doc_number": "string","cert_issue_date": null,"cert_expiration_date": null,"is_cert_permanent": true,"attachments": [{"file_id": "string","file_flag": "FRONT","attachment_type": "Unified_Social_Credit_ID"}]}],"attachments": [{"file_id": "string","file_flag": "FRONT","attachment_type": "Unified_Social_Credit_ID"}]},"corporate_members": [{"company_member_type": "LEGALPERSON","full_name": "string","full_name_en": "string","first_name": "string","middle_name": "string","last_name": "string","birthday": null,"residential_address": {"addr_country": "CN","state": "string","city": "string","district": "string","postal_code": "string","address_line_one": "string","address_line_two": "string","address_proof_type": "BANK_OR_CARD_STATEMENT","attachment": "string","extend_one": "string"},"email": "string","nationality": "US","individual_doc": [{"id_country": "CN","cert_type": "ID_CARD","cert_no": "string","cert_issue_date": null,"cert_expiration_date": null,"is_cert_permanent": true,"attachments": [{"file_id": "string","file_flag": "FRONT","attachment_type": "ID_CARD"}]}],"attachments": [{"file_id": "string","file_flag": "FRONT","attachment_type": "Unified_Social_Credit_ID"}]}]}
```

Response 200:
```json
{"account_id": "string","apply_id": "string","email": "string","name": "string","country_code": "US","entity_type": "CORPORATE","phone_district": "CN","phone": "string","identifier": "string","status": "INIT"}
```

---

#### POST /llg-accounts/individual
**提交个人账户实名认证**

Request:
```json
{"region": "CN","individual_basic": {"full_name": "string","full_name_en": "string","first_name": "string","middle_name": "string","last_name": "string","birthday": null,"residential_address ": {"addr_country": "CN","state": "string","city": "string","district": "string","postal_code": "string","address_line_one": "string","address_line_two": "string","address_proof_type": "BANK_OR_CARD_STATEMENT","attachment": "string","extend_one": "string"},"phone": "string","nationality": "US","monthly_income": "string","business_category_1": "Online Seller or Retailer","business_category_2": "Computers & Electronics","individual_doc": [{"id_country": "CN","cert_type": "ID_CARD","cert_no": "string","cert_issue_date": null,"cert_expiration_date": null,"is_cert_permanent": true,"attachments": [{"file_id": "string","file_flag": "FRONT","attachment_type": "HOUSEHOLD_REGISTER"}]}]}}
```

Response 200:
```json
{"account_id": "string","apply_id": "string","email": "string","name": "string","country_code": "US","entity_type": "CORPORATE","phone_district": "CN","phone": "string","identifier": "string","status": "INIT"}
```

---

#### POST /llg-accounts/authorize
**账户授权**

Request:
```json
{"account_id": "string","client_id": "string"}
```

Response 200:
```json
{"authorization_code": "string"}
```

---

### 账户余额

#### GET /llg-balances
**查询账户余额**

Request:
```json
[{"currency": "string","available_amount": "string","pending_amount": "string","reserved_amount": "string"}]
```

Response 200:
```json
[{"currency": "string","available_amount": "string","pending_amount": "string","reserved_amount": "string"}]
```

---

### 收款账户（VBA）

#### POST /llg-receiving/accounts
**创建收款账户**

Request:
```json
{"country_code": "string","currency": "string","receive_category": ["string"],"nick_name": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"id": "string","nickname": "string","bank_info": {"account_type": "Checking","account_holders_name": "string","bank_account_number": "string","bank_name": "string","bank_country_region": "string","bank_address": "string","bank_id": "string","routing_info": {"routing_type": "SWIFT","routing_value": "string"},"create_time": null},"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"status": "APPLYING","create_time": null}
```

---

#### GET /llg-receiving/accounts
**查询收款账户列表**

Response 200:
```json
[{"id": "string","nickname": "string","bank_info": {"account_type": "Checking","account_holders_name": "string","bank_account_number": "string","bank_name": "string","bank_country_region": "string","bank_address": "string","bank_id": "string","routing_info": {"routing_type": "SWIFT","routing_value": "string"},"create_time": null},"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"status": "APPLYING","create_time": null}]
```

---

#### GET /llg-receiving/accounts/{id}
**查询收款账户详情**

Response 200:
```json
{"id": "string","nickname": "string","bank_info": {"account_type": "Checking","account_holders_name": "string","bank_account_number": "string","bank_name": "string","bank_country_region": "string","bank_address": "string","bank_id": "string","routing_info": {"routing_type": "SWIFT","routing_value": "string"},"create_time": null},"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"status": "APPLYING","create_time": null}
```

---

### 收款

#### POST /llg-receivings/deposit
**确认收款**

Request:
```json
{"request_id": "string","id": "string","business_type": "ECOMMERCE","action_type": "PROCESS","transaction_document_list": [{"transaction_document_id": "string","relation_amount": "string","relation_currency": "string"}],"reason": "string"}
```

Response 200:
```json
{"action_type": "PROCESS","action_time": null,"id": "string","status": "PROCESSING"}
```

---

### 银行账户收款人

#### GET /llg-contacts/bank/list
**查询银行账户收款人**

Request:
```json
{"page": 0,"page_size": 0,"keyword": "string"}
```

Response 200:
```json
{"page_list": [{"id": "string","entity_type": "CORPORATE","country_code": "string","email": "string","name": "string","merchant_client_id": "string","payer_merchant_client_id": "string","cert_type": "ID_CARD","cert_no": "string","phone_number": "string","phone_district": "st","address": {"country_code": "string","city": "string","state": "string","line1": "string","line2": "string","postcode": "string"},"bank_account_detail": {"bank_country_code": "string","account_holder_name": "string","account_holder_type": "string","account_currency": "string","account_number": "string","clearing_system": "SWIFT","swift_code": "string","iban": "string","bank_code": "string","branch_code": "string","routing_number": "string","sort_code": "string","transit_number": "string","institution_number": "string"},"status": "REJECTED","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"file_ids": ["string"]}],"total_count": 0}
```

---

#### GET /llg-contacts/bank/{id}
**查询单个银行账户收款人**

Response 200:
```json
{"address": {"country_code": "NL","city": "gerg","postcode": "32432","state": "e","line2": "asda","line1": "add"},"entity_type": "CORPORATE","type": "BANK_ACCOUNT","bank_info": {"account_number": "DE75512108001245126199","account_currency": "EUR","bank_country_code": "NL","swift_code": "45346364363","iban": "DE75512108001245126199","bank_address": "NL","holder_type": "CORPORATE","holder_name": "dsdfgdfg"},"user_id": "2022042512674869","base_info": {"country_code": "NL","corporate_name": "dsgdgdsgf","email": "idra@foxmail.com"},"id": "910036527140438742016","status": "ACCEPTED"}
```

---

#### DELETE /llg-contacts/bank/{id}
**删除银行账户收款人**

Response 200:
```json
null
```

---

#### POST /llg-contacts/bank
**创建银行账户收款人**

Request:
```json
{"email": "string","nickname": "string","merchant_client_id": "string","address": {"country_code": "string","city": "string","state": "string","line1": "string","line2": "string","postcode": "string"},"bank_account_detail": {"bank_country_code": "string","account_holder_name": "string","account_holder_type": "string","account_currency": "string","account_number": "string","clearing_system": "SWIFT","swift_code": "string","iban": "string","bank_code": "string","branch_code": "string","routing_number": "string","sort_code": "string","transit_number": "string","institution_number": "string"},"file_ids": ["string"],"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"id": "string","entity_type": "CORPORATE","country_code": "string","email": "string","name": "string","merchant_client_id": "string","payer_merchant_client_id": "string","cert_type": "ID_CARD","cert_no": "string","phone_number": "string","phone_district": "st","address": {"country_code": "string","city": "string","state": "string","line1": "string","line2": "string","postcode": "string"},"bank_account_detail": {"bank_country_code": "string","account_holder_name": "string","account_holder_type": "string","account_currency": "string","account_number": "string","clearing_system": "SWIFT","swift_code": "string","iban": "string","bank_code": "string","branch_code": "string","routing_number": "string","sort_code": "string","transit_number": "string","institution_number": "string"},"status": "REJECTED","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"file_ids": ["string"]}
```

---

#### GET /llg-contacts/bank/merchant-client-id/{merchant_client_id}
**根据外部id查询银行账户收款人**

Response 200:
```json
{"id": "string","entity_type": "CORPORATE","country_code": "string","email": "string","name": "string","merchant_client_id": "string","payer_merchant_client_id": "string","cert_type": "ID_CARD","cert_no": "string","phone_number": "string","phone_district": "st","address": {"country_code": "string","city": "string","state": "string","line1": "string","line2": "string","postcode": "string"},"bank_account_detail": {"bank_country_code": "string","account_holder_name": "string","account_holder_type": "string","account_currency": "string","account_number": "string","clearing_system": "SWIFT","swift_code": "string","iban": "string","bank_code": "string","branch_code": "string","routing_number": "string","sort_code": "string","transit_number": "string","institution_number": "string"},"status": "REJECTED","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"file_ids": ["string"]}
```

---

#### DELETE /llg-contacts/bank/merchant-client-id/{merchant_client_id}
**根据外部id删除银行账户收款人**

Response 200:
```json
null
```

---

### 连连账户收款人

#### POST /llg-agreements/signing
**绑定连连账户收款人**

Request:
```json
{"merchant_client_id": "string","merchant_client_name": "string","country_code": "US","agreement_type": "ECOMMERCE-SEND-PAYMENT","redirect_url": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"id": "string","merchant_client_id": "string","merchant_client_name": "string","signing_url": "string","context_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"signing_complete": true,"agreement_no": "string"}
```

---

#### GET /llg-contacts/network/list
**查询所有连连账户收款人**

Request:
```json
{"page": 0,"page_size": 0,"keyword": "string"}
```

Response 200:
```json
{"page_list": [{"id": "string","merchant_client_id": "string","entity_type": "CORPORATE","base_info": {"country_code": "string","corporate_name": "string","email": "string","first_name": "string","middle_name": "string","last_name": "string","nickname": "string"},"status": "REJECTED","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"user_kyc_name": "string","user_kyc_status": "ACCEPTED"}],"total_count": 0}
```

---

#### GET /llg-contacts/network/{id}
**查询单个连连账户收款人**

Response 200:
```json
{"id": "string","merchant_client_id": "string","entity_type": "CORPORATE","base_info": {"country_code": "string","corporate_name": "string","email": "string","first_name": "string","middle_name": "string","last_name": "string","nickname": "string"},"status": "REJECTED","additional_info": [{"name": "string","value": "string"}],"user_kyc_name": "string","user_kyc_status": "ACCEPTED"}
```

---

#### DELETE /llg-contacts/network/{id}
**解绑连连账户收款人**

Response 200:
```json
null
```

---

#### GET /llg-contacts/network/merchant-client-id/{merchant_client_id}
**根据平台商户ID查询连连账户收款人**

Response 200:
```json
{"id": "string","merchant_client_id": "string","entity_type": "CORPORATE","base_info": {"country_code": "string","corporate_name": "string","email": "string","first_name": "string","middle_name": "string","last_name": "string","nickname": "string"},"status": "REJECTED","additional_info": [{"name": "string","value": "string"}],"user_kyc_name": "string","user_kyc_status": "ACCEPTED"}
```

---

#### DELETE /llg-contacts/network/merchant-client-id/{merchant_client_id}
**根据平台商户ID解绑连连账户收款人**

Response 200:
```json
null
```

---

### 收款人

#### POST /llg-beneficiary/connect
**绑定连连账户收款人**

Request:
```json
{"merchant_client_id": "string","merchant_client_name": "string","country_code": "string","agreement_type": "ECOMMERCE-SEND-PAYMENT","redirect_url": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"id": "string","agreement_no": "string","merchant_client_id": "string","merchant_client_name": "string","signing_url": "string","signing_complete": true,"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

---

#### POST /llg-beneficiary
**创建收款人**

Request:
```json
{"beneficiary_type": "LIANLIAN_ACCOUNT","merchant_client_id": "string","entity_type": "CORPORATE","base_info": {"country_code": "string","corporate_name": "string","email": "string","first_name": "string","middle_name": "string","last_name": "string","nickname": "string"},"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"id": "string","beneficiary_type": "BANK_ACCOUNT","status": "string","merchant_client_id": "string","email": "string","nickname": "string","first_name": "string","middle_name": "string","last_name": "string","payer_merchant_client_id": "string","cert_type": "string","cert_no": "string","phone_number": "string","phone_district": "string","address": {"country_code": "string","city": "string","state": "string","line1": "string","line2": "string","postcode": "string"},"bank_account_detail": {"bank_country_code": "string","account_holder_name": "string","account_holder_type": "CORPORATE","account_currency": "string","account_number": "string","bank_name": "string","swift_code": "string","iban": "string","routing_number": "string","sort_code": "string","transit_number": "string","institution_number": "string","bank_code": "string","branch_code": "string","clearing_system": "string"},"file_ids": ["string"],"entity_type": "CORPORATE","base_info": {"country_code": "string","corporate_name": "string","email": "string","first_name": "string","middle_name": "string","last_name": "string","nickname": "string"},"user_kyc_name": "string","user_kyc_status": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"failure_code": "string","failure_reason": "string"}
```

---

#### GET /llg-beneficiary/{id}
**查询单个收款人**

Response 200:
```json
{"id": "string","beneficiary_type": "BANK_ACCOUNT","status": "string","merchant_client_id": "string","email": "string","nickname": "string","first_name": "string","middle_name": "string","last_name": "string","payer_merchant_client_id": "string","cert_type": "string","cert_no": "string","phone_number": "string","phone_district": "string","address": {"country_code": "string","city": "string","state": "string","line1": "string","line2": "string","postcode": "string"},"bank_account_detail": {"bank_country_code": "string","account_holder_name": "string","account_holder_type": "CORPORATE","account_currency": "string","account_number": "string","bank_name": "string","swift_code": "string","iban": "string","routing_number": "string","sort_code": "string","transit_number": "string","institution_number": "string","bank_code": "string","branch_code": "string","clearing_system": "string"},"file_ids": ["string"],"entity_type": "CORPORATE","base_info": {"country_code": "string","corporate_name": "string","email": "string","first_name": "string","middle_name": "string","last_name": "string","nickname": "string"},"user_kyc_name": "string","user_kyc_status": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"failure_code": "string","failure_reason": "string"}
```

---

#### DELETE /llg-beneficiary/{id}
**删除收款人**

Response 200:
```json
null
```

---

#### POST /llg-beneficiary/list
**查询所有收款人**

Request:
```json
{"beneficiary_type": "BANK_ACCOUNT","page": 0,"page_size": 0}
```

Response 200:
```json
{"page_list": [{"id": "string","beneficiary_type": "BANK_ACCOUNT","status": "string","merchant_client_id": "string","email": "string","nickname": "string","first_name": "string","middle_name": "string","last_name": "string","payer_merchant_client_id": "string","cert_type": "string","cert_no": "string","phone_number": "string","phone_district": "string","address": {"country_code": "string","city": "string","state": "string","line1": "string","line2": "string","postcode": "string"},"bank_account_detail": {"bank_country_code": "string","account_holder_name": "string","account_holder_type": "CORPORATE","account_currency": "string","account_number": "string","bank_name": "string","swift_code": "string","iban": "string","routing_number": "string","sort_code": "string","transit_number": "string","institution_number": "string","bank_code": "string","branch_code": "string","clearing_system": "string"},"file_ids": ["string"],"entity_type": "CORPORATE","base_info": {"country_code": "string","corporate_name": "string","email": "string","first_name": "string","middle_name": "string","last_name": "string","nickname": "string"},"user_kyc_name": "string","user_kyc_status": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"failure_code": "string","failure_reason": "string"}],"total_count": 0}
```

---

#### GET /llg-beneficiary/merchant-client-id/{merchant_client_id}
**根据外部商户ID查询收款人**

Response 200:
```json
{"id": "string","beneficiary_type": "BANK_ACCOUNT","status": "string","merchant_client_id": "string","email": "string","nickname": "string","first_name": "string","middle_name": "string","last_name": "string","payer_merchant_client_id": "string","cert_type": "string","cert_no": "string","phone_number": "string","phone_district": "string","address": {"country_code": "string","city": "string","state": "string","line1": "string","line2": "string","postcode": "string"},"bank_account_detail": {"bank_country_code": "string","account_holder_name": "string","account_holder_type": "CORPORATE","account_currency": "string","account_number": "string","bank_name": "string","swift_code": "string","iban": "string","routing_number": "string","sort_code": "string","transit_number": "string","institution_number": "string","bank_code": "string","branch_code": "string","clearing_system": "string"},"file_ids": ["string"],"entity_type": "CORPORATE","base_info": {"country_code": "string","corporate_name": "string","email": "string","first_name": "string","middle_name": "string","last_name": "string","nickname": "string"},"user_kyc_name": "string","user_kyc_status": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"failure_code": "string","failure_reason": "string"}
```

---

#### DELETE /llg-beneficiary/merchant-client-id/{merchant_client_id}
**根据外部商户ID删除收款人**

Response 200:
```json
null
```

---

### 付款人

#### POST /llg-contacts/payer
**创建付款人**

Request:
```json
{"merchant_client_id": "string","payer_type": "INDIVIDUAL","payer_name": "string","cert_no": "string","cert_type": "ID_CARD","country_code": "string","phone_number": "string","phone_district": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"id": "string","merchant_client_id": "string","payer_type": "CORPORATE","payer_name": "string","cert_no": "string","cert_type": "ID_CARD","country_code": "string","phone_number": "string","phone_district": "string","status": "REJECTED","failure_reason": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"create_time": null,"update_time": null}
```

---

#### GET /llg-contacts/payer/{id}
**查询单个付款人**

Response 200:
```json
{"id": "string","merchant_client_id": "string","payer_type": "CORPORATE","payer_name": "string","cert_type": "","cert_no": "string","country_code": "CN","phone_number": "string","phone_district": "CN","file_ids": "array","status": "REJECTED","address": {"city": "string","state": "string","postcode": "string","line1": "string","line2": "string"}}
```

---

#### DELETE /llg-contacts/payer/{id}
**删除付款人**

Response 200:
```json
null
```

---

#### GET /llg-contacts/payer/merchant-client-id/{merchant_client_id}
**根据外部id查询付款人**

Response 200:
```json
{"id": "string","merchant_client_id": "string","payer_type": "CORPORATE","payer_name": "string","cert_type": "","cert_no": "string","country_code": "CN","phone_number": "string","phone_district": "CN","status": "REJECTED","address": {"city": "string","state": "string","postcode": "string","line1": "string","line2": "string"}}
```

---

#### DELETE /llg-contacts/payer/merchant-client-id/{merchant_client_id}
**根据外部id删除付款人**

Response 200:
```json
null
```

---

#### GET /llg-contacts/payer/list
**查询付款人**

Request:
```json
{"page": 0,"page_size": 0,"keyword": "string"}
```

Response 200:
```json
{"page_list": [{"id": "string","merchant_client_id": "string","payer_type": "CORPORATE","payer_name": "string","cert_no": "string","cert_type": "ID_CARD","country_code": "string","phone_number": "string","phone_district": "string","status": "REJECTED","failure_reason": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"create_time": null,"update_time": null}],"total_count": 0}
```

---

### 付款交易

#### GET /llg-payouts/{request_id}
**查询付款交易**

Response 200:
```json
{"id": "string","request_id": "string","payee_id": "string","payee_merchant_client_id": "string","account_id": "string","payee_info": {"nickname": "string","cert_type": "ID_CARD","cert_no": "string","phone_number": "string","phone_district": "st","address": {"country_code": "string","city": "string","state": "string","line1": "string","line2": "string","postcode": "string"},"bank_account_detail": {"bank_country_code": "string","account_holder_name": "string","account_holder_type": "string","account_currency": "string","account_number": "string","bank_name": "string","bank_address": "string","clearing_system": "SWIFT","swift_code": "string","iban": "string","bank_code": "string","routing_number": "string","sort_code": "string","transit_number": "string","institution_number": "string"},"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"file_ids": ["string"]},"conversion": {"sell_currency": "string","sell_amount": "string","rate_id": "string","rate": "string","base_currency": "string","buy_currency": "string","buy_amount": "string"},"source_currency": "string","source_amount": "string","target_currency": "string","target_amount": "string","fee": {"currency": "string","amount": "string"},"purpose": "string","refund_currency": "string","refund_amount": "string","failure_code": "string","failure_reason": "string","status": "PROCESSING","file_ids": [ ],"reference": "string","material": {"merchant_client_id": "string","transaction_document_list": [{"transaction_document_id": "string","relation_amount": "string","relation_currency": "string"}]},"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"completed_time": null,"refunded_time": null,"create_time": null}
```

---

#### POST /llg-payouts
**创建付款交易**

Request:
```json
{"request_id": "string","payee_id": "string","payee_merchant_client_id": "string","account_id": "string","rate_id": "string","source_currency": "string","target_currency": "string","source_amount": "string","target_amount": "string","file_ids": [ ],"reference": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"id": "string","request_id": "string","payee_id": "string","payee_merchant_client_id": "string","account_id": "string","payee_info": {"nickname": "string","cert_type": "ID_CARD","cert_no": "string","phone_number": "string","phone_district": "st","address": {"country_code": "string","city": "string","state": "string","line1": "string","line2": "string","postcode": "string"},"bank_account_detail": {"bank_country_code": "string","account_holder_name": "string","account_holder_type": "string","account_currency": "string","account_number": "string","bank_name": "string","bank_address": "string","clearing_system": "SWIFT","swift_code": "string","iban": "string","bank_code": "string","routing_number": "string","sort_code": "string","transit_number": "string","institution_number": "string"},"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"file_ids": ["string"]},"conversion": {"sell_currency": "string","sell_amount": "string","rate_id": "string","rate": "string","base_currency": "string","buy_currency": "string","buy_amount": "string"},"source_currency": "string","source_amount": "string","target_currency": "string","target_amount": "string","fee": {"currency": "string","amount": "string"},"purpose": "string","refund_currency": "string","refund_amount": "string","failure_code": "string","failure_reason": "string","status": "PROCESSING","file_ids": [ ],"reference": "string","material": {"merchant_client_id": "string","transaction_document_list": [{"transaction_document_id": "string","relation_amount": "string","relation_currency": "string"}]},"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"completed_time": null,"refunded_time": null,"create_time": null}
```

---

#### POST /llg-conversions/lockfx
**锁定交易汇率**

Request:
```json
{"sell_currency": "string","buy_currency": "string","validity": "T_0"}
```

Response 200:
```json
{"rate_id": "string","rate": "string","base_currency": "string","sell_currency": "string","buy_currency": "string","validity": "T_0","valid_strarting_after": "string","valid_ending_before": "string"}
```

---

### 提现

#### POST /llg-withdraw
**发起提现**

Request:
```json
{"request_id": "string","beneficiary_id": "string","business_order_id": "string","withdraw_currency": "string","withdraw_amount": "string","reference": "string","transaction_document_type": "REGULAR","transaction_document_list": [{"transaction_document_id": "string","relation_amount": "string","relation_currency": "string"}],"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"request_id": "string","business_order_id": "string","beneficiary_id": "string","conversion": {"sell_currency": "string","sell_amount": "string","rate_id": "string","rate": "string","base_currency": "string","buy_currency": "string","buy_amount": "string","expire_time": null,"create_time": null},"withdraw_currency": "string","withdraw_amount": "string","send_currency": "string","send_amount": "string","fee": {"currency": "string","amount": "string"},"refund_currency": "string","refund_amount": "string","failure_code": "string","failure_reason": "string","status": "PROCESSING","reference": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"create_time": null}
```

---

#### GET /llg-withdraw/{request_id}
**查询提现记录**

Response 200:
```json
{"request_id": "string","business_order_id": "string","beneficiary_id": "string","conversion": {"sell_currency": "string","sell_amount": "string","rate_id": "string","rate": "string","base_currency": "string","buy_currency": "string","buy_amount": "string","expire_time": null,"create_time": null},"withdraw_currency": "string","withdraw_amount": "string","send_currency": "string","send_amount": "string","fee": {"currency": "string","amount": "string"},"refund_currency": "string","refund_amount": "string","failure_code": "string","failure_reason": "string","status": "PROCESSING","reference": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"create_time": null}
```

---

### 试算

#### POST /llg-estimate
**试算**

Request:
```json
{"transaction_type": "string","pay_currency": "string","pay_amount": "string","send_currency": "string","send_amount": "string","rate_id": "string","account_id": "string","beneficiary": {"country": "string","clearing_system": "string"},"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"transaction_type": "string","pay_currency": "string","pay_amount": "string","send_currency": "string","send_amount": "string","rate_id": "string","account_id": "string","beneficiary": {"country": "string","clearing_system": "string"},"conversion": {"sell_currency": "string","sell_amount": "string","rate_id": "string","rate": "string","base_currency": "string","buy_currency": "string","buy_amount": "string","create_time": null,"expire_time": null},"fee": {"currency": "string","amount": "string"},"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

---

### 支付‍

#### GET /llg-request-payments/{request_id}
**查询支付**

Response 200:
```json
{"id": "string","request_id": "string","account_id": "string","payer_id": "string","payer_account_id": "string","payer_name": "string","amount": "12.23","currency": "USD","purpose": "string","reference": "string","expire_time": null,"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"return_url": "string","request_payment_url": "string","status": "UNPAID"}
```

---

#### POST /llg-request-payments/url
**请求支付**

Request:
```json
{"request_id": "string","amount": "string","currency": "string","purpose": "string","reference": "string","expire_time": 0,"additionalInfo": [{"name": "string","value": "string"}],"return_url": "string"}
```

Response 200:
```json
{"id": "string","request_id": "string","account_id": "string","payer_id": "string","payer_account_id": "string","payer_name": "string","amount": "string","currency": "string","purpose": "string","reference": "string","expire_time": null,"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"return_url": "string","request_payment_url": "string","status": "UNPAID"}
```

---

#### POST /llg-request-payments/cancel
**取消支付**

Request:
```json
{"request_id": "string"}
```

Response 200:
```json
{"result": true}
```

---

### 退款‍

#### POST /llg-receipt/refund
**发起退款**

Request:
```json
{"request_id": "string","request_payment_id": "string","send_currency": "string","send_amount": "string","reference": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"id": "string","request_id": "string","request_payment_id": "string","pay_currency": "string","pay_amount": "string","send_currency": "string","send_amount": "string","fee": {"currency": "string","amount": "string"},"failure_code": "string","failure_reason": "string","status": "PROCESSING","reference": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"create_time": null}
```

---

#### GET /llg-receipt/refund/{request_id}
**查询退款**

Response 200:
```json
{"id": "string","request_id": "string","request_payment_id": "string","pay_currency": "string","pay_amount": "string","send_currency": "string","send_amount": "string","fee": {"currency": "string","amount": "string"},"failure_code": "string","failure_reason": "string","status": "PROCESSING","reference": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"create_time": null}
```

---

### 支付

#### POST /acquire-request-payment/url
**发起支付**

Request:
```json
{"request_id": "string","business_order_id": "string","amount": "string","currency": "string","payment_method": "Pay with LianLian","customer": {"customer_id": "string","customer_name": "string","customer_country": "string","customer_type": "string"},"orders": [{"order_id": "string","order_amount": "string","order_currency": "string","order_description": "string","purchase_time": 0,"shipping": {"carrier": "string"},"product_id": "string","product_name": "string","product_count": "string","goods_category": "string"}],"expiry_time": null,"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"return_url": "string"}
```

Response 200:
```json
{"request_id": "string","business_order_id": "string","amount": "string","currency": "string","payment_method": "Pay with LianLian","customer": {"customer_id": "string","customer_name": "string","customer_country": "string","customer_type": "string"},"orders": [{"order_id": "string","order_amount": "string","order_currency": "string","order_description": "string","purchase_time": 0,"shipping": {"carrier": "string"},"product_id": "string","product_name": "string","product_count": "string","goods_category": "string"}],"expiry_time": null,"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"return_url": "string","payment_request_url": "string","status": "UNPAID"}
```

---

#### POST /acquire-request-payment/cancel
**取消支付**

Request:
```json
{"request_id": "string"}
```

Response 200:
```json
{"result": true}
```

---

#### GET /acquire-request-payment/{request_id}
**查询支付**

Response 200:
```json
{"id": "string","request_id": "string","amount": "12.23","currency": "USD","payment_method": "Pay with LianLian","customer": {"customer_id": "string","customer_name": "string","customer_country": "string","customer_type": "string"},"orders": [{"order_id": "string","order_amount": "string","order_currency": "string","order_description": "string","purchase_time": 0,"shipping": {"carrier": "string"},"product_id": "string","product_name": "string","product_count": "string","goods_category": "string"}],"expiry_time": null,"additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"pay_success_time": 0,"create_time": 0,"payment_status": "PROCESSING"}
```

---

### 退款

#### POST /acquire-payment/refund
**发起退款**

Request:
```json
{"request_id": "string","request_payment_id": "string","send_currency": "string","send_amount": "string","reference": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"}}
```

Response 200:
```json
{"id": "string","request_id": "string","request_payment_id": "string","pay_currency": "string","pay_amount": "string","send_currency": "string","send_amount": "string","fee": {"currency": "string","amount": "string"},"failure_code": "string","failure_reason": "string","status": "PROCESSING","reference": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"create_time": null}
```

---

#### GET /acquire-payment/refund/{request_id}
**查询退款**

Response 200:
```json
{"id": "string","request_id": "string","request_payment_id": "string","pay_currency": "string","pay_amount": "string","send_currency": "string","send_amount": "string","fee": {"currency": "string","amount": "string"},"failure_code": "string","failure_reason": "string","status": "PROCESSING","reference": "string","additional_info": {"phone": "xxxxx","remark": "xxxxxxx","business_order_id": "string"},"create_time": null}
```

---

### 对账

#### POST /acquire-settlement-report
**查询结算汇总**

Request:
```json
{"page": 0,"page_size": 0,"start_time": null,"end_time": null}
```

Response 200:
```json
{"page_list": [{"id": "string","file_id": "string","total_payments": 0,"total_refunds": 0,"settlement_amount": "12.23","settlement_currency": "USD","create_time": 0,"status": "SUCCESS","completion_time": 0}],"total_count": 0}
```

---

#### POST /api/v1/reports/download/token
**下载结算明细**

Request:
```json
{"id": "string"}
```

Response 200:
```json
null
```

---

### 虚拟信用卡

#### POST /service/agreement
**开通服务**

Request:
```json
{"agreed_to_terms_and_conditions": true,"agreement_id": "string","payment_method": ["Advertising / Affiliate marketing"]}
```

Response 200:
```json
{"status": "NOT_APPLY","payment_method": ["Advertising / Affiliate marketing"],"create_time": null}
```

---

#### POST /cards
**申请卡**

Request:
```json
{"card_name": "string","contact_email": "string","currency": "USD","per_transaction_limit": "string","daily_limit": "string","monthly_limit": "string","accumulated_spend_limit": "string"}
```

Response 200:
```json
{"card_id": "string","card_name": "string","contact_email": "string","currency": "string","per_transaction_limit": "string","daily_limit": "string","monthly_limit": "string","accumulated_spend_limit": "string","status": "APPLYING","card_number": "string","create_time": null}
```

---

#### POST /cards/limits
**设置卡的限额**

Request:
```json
{"card_id": "string","per_transaction_limit": "string","daily_limit": "string","monthly_limit": "string","accumulated_spend_limit": "string"}
```

Response 200:
```json
{"card_id": "string","card_name": "string","contact_email": "string","currency": "string","status": "APPLYING","card_number": "string","per_transaction_limit": "string","daily_limit": "string","monthly_limit": "string","accumulated_spend_limit": "string","create_time": null}
```

---

#### POST /cards/cancel
**注销卡**

Request:
```json
{"card_id": "string"}
```

Response 200:
```json
{"card_id": "string","card_name": "string","contact_email": "string","currency": "string","status": "APPLYING","card_number": "string","per_transaction_limit": "string","daily_limit": "string","monthly_limit": "string","accumulated_spend_limit": "string","create_time": null}
```

---

#### GET /cards/list
**获取全部卡**

Request:
```json
{"page": 0,"page_size": 0,"search": "string","status": "APPLYING"}
```

Response 200:
```json
{"page_list": [{"card_id": "string","card_name": "string","contact_email": "string","currency": "string","status": "APPLYING","card_number": "string","per_transaction_limit": "string","daily_limit": "string","monthly_limit": "string","accumulated_spend_limit": "string","create_time": null}],"total_count": 0}
```

---

#### GET /cards/details/{card_id}
**获取卡的详细信息**

Response 200:
```json
{"card_id": "string","card_name": "string","contact_email": "string","currency": "string","status": "APPLYING","card_number": "string","per_transaction_limit": "string","daily_limit": "string","monthly_limit": "string","accumulated_spend_limit": "string","create_time": null}
```

---

#### GET /cards/sensitive/details/{card_id}
**获取卡片敏感信息**

Response 200:
```json
{"card_id": "string","card_name": "string","card_number": "string","currency": "string","cvv": "string","expiry_date": "string"}
```

---

#### GET /cards/sensitive/details/url/{card_id}
**获取敏感卡片信息访问链接**

Response 200:
```json
{"card_id": "string","card_name": "string","contact_email": "string","currency": "string","status": "APPLYING","card_number": "string","return_url": "string","create_time": null}
```

---

#### GET /cards/authorizations
**获取预授权交易**

Request:
```json
{"page": 0,"page_size": 0,"card_id": "string","id": "string","status": "SUCCESS"}
```

Response 200:
```json
{"page_list": [{"id": "string","original_id": "string","card_id": "string","card_name": "string","status": "SUCCESS","merchant_category_code": "string","merchant_name": "string","transaction_currency": "string","transaction_amount": "string","auth_type": "string","failure_code": "string","failure_reason": "string","create_time": null}],"total_count": 0}
```

---

#### GET /cards/settlement
**获取卡片结算记录**

Request:
```json
{"page": 0,"page_size": 0,"card_id": "string","id": "string","status": "PROCESSING"}
```

Response 200:
```json
{"page_list": [{"id": "string","original_id": "string","card_id": "string","card_name": "string","status": "PROCESSING","merchant_category_code": "string","merchant_name": "string","transaction_currency": "string","transaction_amount": "string","settlement_type": "string","create_time": null}],"total_count": 0}
```

---

### 交易查询

#### GET /llg-transactions
**查询所有交易**

Request:
```json
{"page": 0,"page_size": 0,"search": "string","start_time": null,"end_time": null,"status": "PENDING","type": "PAYOUT","currency": "string"}
```

Response 200:
```json
{"data": [{"id": "string","request_id": "string","business_order_id": "string","amount": "string","currency": "string","name": "string","type": "PAYOUT","user_id": "string","status": "PROCESSING","create_time": 0}],"total_count": 1}
```

---

### 文件

#### POST /api/v1/files/upload
**上传文件**

Request:
```json
{"id": "string"}
```

Response 200:
```json
{"id": "string"}
```

---

#### POST /api/v1/files/download
**下载文件**

Request:
```json
{"id": "string"}
```

Response 200:
```json
null
```

---

### 贸易材料

#### POST /llg-document/transaction/document
**创建贸易材料**

Request:
```json
{"request_id": "string","payer_id": "string","payer_merchant_client_id": "string","payee_id": "string","payee_merchant_client_id": "string","business_type": "ECOMMERCE","purpose": "PAYOUT","counterparty_details": {"name": "string","country_code": "US"},"trade_time": null,"trade_currency": "string","trade_amount": "string","business_details": {"website": "string","product_info": [{"product_name": "string","quantity": "string","service_detail": "string","service_time": "string","unit": "string","product_id": "string","product_category": "APPAREL"}],"logistic_info": {"delivered": "TRUE","buyer_flag": "NEW_BUYER","destination": "US","delivery_date": null,"estimated_delivery_date": null,"delivery_mode": "CFR","shipping_type": "MARINE_TRANSPORT","logistics_company": "string","logistics_order_no": "string"},"attachments": [{"attachment_type": "CONTRACT_DOCUMENTS","file_id": "string"}]}}
```

Response 200:
```json
{"request_id": "string","merchant_client_id": "string","contract_no": "string","business_type": "ECOMMERCE","original_order_type": "GOODS","purpose": "PAYOUT","owner_type": "BENEFICIARY","owner_id": "string","template": "REGULAR","transaction_document_id": "string","counterparty_details": {"name": "string","country_code": "US"},"trade_time": null,"trade_currency": "string","trade_amount": "string","business_details": {"website": "string","product_info": [{"product_name": "string","quantity": "string","service_detail": "string","service_time": "string","unit": "string","product_id": "string","product_category": "APPAREL"}],"logistic_info": {"delivered": "TRUE","buyer_flag": "NEW_BUYER","destination": "US","delivery_date": null,"estimated_delivery_date": null,"delivery_mode": "CFR","shipping_type": "MARINE_TRANSPORT","logistics_company": "string","logistics_order_no": "string"},"attachments": [{"attachment_type": "CONTRACT_DOCUMENTS","file_id": "string"}]},"memo": "string","create_time": null,"status": "DENIED","failure_code": "string","failure_reason": "string"}
```

---

#### GET /llg-document/transaction/document/{id}
**查询单条贸易材料**

Response 200:
```json
{"request_id": "string","payer_id": "string","payer_merchant_client_id": "string","payee_id": "string","payee_merchant_client_id": "string","contract_no": "string","business_type": "ECOMMERCE","purpose": "PAYOUT","template": "REGULAR","counterparty_details": {"name": "string","country_code": "US"},"trade_time": null,"trade_currency": "string","trade_amount": "string","currency_type": "string","source_currency": "string","target_currency": "string","pre_charge_money": "string","business_details": {"website": "string","product_info": [{"product_name": "string","quantity": "string","service_detail": "string","service_time": "string","unit": "string","product_id": "string","product_category": "APPAREL"}],"logistic_info": {"delivered": "TRUE","buyer_flag": "NEW_BUYER","destination": "US","delivery_date": null,"estimated_delivery_date": null,"delivery_mode": "CFR","shipping_type": "MARINE_TRANSPORT","logistics_company": "string","logistics_order_no": "string"},"attachments": [{"attachment_type": "CONTRACT_DOCUMENTS","file_id": "string"}]},"transaction_document_id": "string","create_time": null,"update_time": null,"status": "PROCESSING","failure_code": "string","failure_reason": "string","total_quota": "string","available_quota": "string","used_quota": "string","available_quota_receive": "string","used_quota_receive": "string","available_quota_payout": "string","used_quota_payout": "string"}
```

---

#### GET /llg-document/transaction/document/list
**查询贸易材料列表**

Request:
```json
{"business_type": "ECOMMERCE","start_time": null,"end_time": null,"request_id": "string","owner_type": "BENEFICIARY","owner_id": "string","purpose": "PAYOUT","status": "PROCESSING","transaction_document_id": "string","currency": "string","page": 0,"page_size": 0}
```

Response 200:
```json
{"page_list": [{"request_id": "string","payer_id": "string","payer_merchant_client_id": "string","payee_id": "string","payee_merchant_client_id": "string","contract_no": "string","business_type": "ECOMMERCE","purpose": "PAYOUT","template": "REGULAR","counterparty_details": {"name": "string","country_code": "US"},"trade_time": null,"trade_currency": "string","trade_amount": "string","currency_type": "string","source_currency": "string","target_currency": "string","pre_charge_money": "string","business_details": {"website": "string","product_info": [{"product_name": "string","quantity": "string","service_detail": "string","service_time": "string","unit": "string","product_id": "string","product_category": "APPAREL"}],"logistic_info": {"delivered": "TRUE","buyer_flag": "NEW_BUYER","destination": "US","delivery_date": null,"estimated_delivery_date": null,"delivery_mode": "CFR","shipping_type": "MARINE_TRANSPORT","logistics_company": "string","logistics_order_no": "string"},"attachments": [{"attachment_type": "CONTRACT_DOCUMENTS","file_id": "string"}]},"transaction_document_id": "string","create_time": null,"update_time": null,"status": "PROCESSING","failure_code": "string","failure_reason": "string","total_quota": "string","available_quota": "string","used_quota": "string","available_quota_receive": "string","used_quota_receive": "string","available_quota_payout": "string","used_quota_payout": "string"}],"total_count": 0}
```

---

#### GET /llg-document/quota
**查询材料额度**

Request:
```json
{"payer_id": "string","payee_id": "string","transaction_document_batch_ids": ["string"],"currency": "string"}
```

Response 200:
```json
{"merchant_client_id": "string","transaction_document_quota_list": [{"transaction_document_batch_id": "string","available_quota": "string","currency": "string"}],"amount": "string","currency": "string"}
```

---
