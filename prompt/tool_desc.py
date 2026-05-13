"""工具描述集中管理：description + parameters + 中文名映射"""

TOOL_NAMES_CN = {
    "get_balance": "查询钱包余额",
    "get_transactions": "查询到账记录",
    "get_exchange_rate": "查询实时汇率",
    "exchange_strategy": "分析结汇策略",
    "get_report": "生成收款报表",
    "check_alerts": "检测异常交易",
    "lianlian_account": "账户管理",
    "lianlian_receiving": "收款账户管理",
    "lianlian_contacts": "联系人管理",
    "lianlian_payer": "付款人管理",
    "lianlian_beneficiary": "收款人管理",
    "lianlian_payout": "付款操作",
    "lianlian_withdraw": "提现操作",
    "lianlian_estimate": "费用试算",
    "lianlian_payment": "收单支付",
    "lianlian_card": "虚拟卡管理",
    "lianlian_transaction": "交易查询",
    "lianlian_settlement": "收单结算",
    "_fetch_skill": "查询操作模式",
    "_fetch_profile": "查询用户画像",
    "manage_subscription": "管理订阅提醒",
}

TOOL_DESCRIPTIONS = {
    "get_balance": {
        "description": "查询连连支付钱包余额，支持查询所有币种或指定币种的可用余额、冻结金额和在途资金",
        "parameters": {
            "type": "object",
            "properties": {
                "currency": {
                    "type": "string",
                    "description": "币种代码（USD/EUR/MYR），不传则返回所有币种",
                }
            },
            "required": [],
        },
    },
    "get_transactions": {
        "description": "查询电商平台收款到账记录（Amazon/Shopee等平台结算入账），可按天数、平台、状态筛选",
        "parameters": {
            "type": "object",
            "properties": {
                "days": {
                    "type": "integer",
                    "description": "查询最近 N 天的记录，默认 7 天",
                    "default": 7,
                },
                "platform": {
                    "type": "string",
                    "description": "平台名称筛选（Amazon US / Amazon EU / Shopee MY）",
                },
                "status": {
                    "type": "string",
                    "enum": ["pending", "arrived", "abnormal"],
                    "description": "状态筛选：pending=在途, arrived=已到账, abnormal=异常",
                },
            },
            "required": [],
        },
    },
    "get_exchange_rate": {
        "description": "查询实时汇率和近期趋势，支持 USD/CNY、EUR/CNY、MYR/CNY 等货币对，并给出结汇建议",
        "parameters": {
            "type": "object",
            "properties": {
                "currency_pair": {
                    "type": "string",
                    "description": "货币对，如 USD/CNY、EUR/CNY、MYR/CNY",
                },
                "include_suggestion": {
                    "type": "boolean",
                    "description": "是否包含结汇建议，默认 true",
                    "default": True,
                },
            },
            "required": [],
        },
    },
    "exchange_strategy": {
        "description": "结汇策略分析工具：提供MA均线信号、目标汇率检查、分批结汇模拟计算",
        "parameters": {
            "type": "object",
            "properties": {
                "currency_pair": {
                    "type": "string",
                    "description": "货币对，如 USD/CNY",
                    "default": "USD/CNY",
                },
                "action": {
                    "type": "string",
                    "enum": ["ma_signal", "target_check", "batch_simulate"],
                    "description": "策略类型：ma_signal=均线信号, target_check=目标汇率检查, batch_simulate=分批结汇模拟",
                },
                "amount": {
                    "type": "number",
                    "description": "结汇金额（用于分批模拟）",
                },
                "batches": {
                    "type": "integer",
                    "description": "分批次数（用于分批模拟），默认3",
                    "default": 3,
                },
                "target_rate": {
                    "type": "number",
                    "description": "目标汇率（用于目标检查）",
                },
            },
            "required": ["action"],
        },
    },
    "get_report": {
        "description": "生成收款报表，包括月度/周度收款汇总、手续费统计、各平台占比等",
        "parameters": {
            "type": "object",
            "properties": {
                "period": {
                    "type": "string",
                    "enum": ["week", "month"],
                    "description": "报表周期：week=本周, month=本月",
                    "default": "month",
                },
            },
            "required": [],
        },
    },
    "check_alerts": {
        "description": "检测收款异常，包括：退款率异常、到账金额偏差、超期未到账等情况",
        "parameters": {
            "type": "object",
            "properties": {
                "days": {
                    "type": "integer",
                    "description": "检测最近 N 天的数据，默认 7 天",
                    "default": 7,
                },
            },
            "required": [],
        },
    },
    "_fetch_profile": {
        "description": "获取用户画像详细信息，用于个性化回复",
        "parameters": {
            "type": "object",
            "properties": {
                "keys": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "需要获取的画像字段 key 列表",
                }
            },
            "required": ["keys"],
        },
    },
    "_fetch_skill": {
        "description": "获取沉淀的高频操作模式详情，包含推荐的工具调用顺序，用于处理匹配的用户意图",
        "parameters": {
            "type": "object",
            "properties": {
                "skill_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "需要获取详情的 skill ID 列表",
                }
            },
            "required": ["skill_ids"],
        },
    },
    "manage_subscription": {
        "description": "管理用户的订阅提醒：设置汇率提醒、大额到账提醒、周报推送等。支持添加、取消、查看订阅列表",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["add", "remove", "list"],
                    "description": "操作类型：add=添加订阅, remove=取消订阅, list=查看当前订阅",
                },
                "sub_type": {
                    "type": "string",
                    "enum": ["rate_alert", "weekly_report"],
                    "description": "订阅类型：rate_alert=汇率提醒, weekly_report=周报推送",
                },
                "config": {
                    "type": "object",
                    "description": "订阅配置。rate_alert 需要: {pair: 货币对, threshold: 目标汇率, direction: >=或<=}",
                },
            },
            "required": ["action"],
        },
    },
    "lianlian_account": {
        "description": "连连账户管理：创建账户、查询账户、提交KYC认证、账户授权",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["create", "get", "create_related", "corporate_kyc", "individual_kyc", "authorize"], "description": "操作类型"},
                "email": {"type": "string", "description": "邮箱"},
                "country_code": {"type": "string", "description": "国家代码，如 CN/US"},
                "entity_type": {"type": "string", "enum": ["CORPORATE", "INDIVIDUAL"], "description": "实体类型"},
                "account_id": {"type": "string", "description": "账户ID"},
                "client_id": {"type": "string", "description": "客户端ID（授权用）"},
                "region": {"type": "string", "description": "KYC地区，如 CN"},
            },
            "required": ["action"],
        },
    },
    "lianlian_receiving": {
        "description": "连连收款账户管理：创建VBA收款账户、查询收款账户列表/详情、确认收款入账",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["create_account", "list_accounts", "get_account", "confirm_deposit"], "description": "操作类型"},
                "account_id": {"type": "string", "description": "收款账户ID"},
                "country_code": {"type": "string", "description": "国家代码"},
                "currency": {"type": "string", "description": "币种"},
                "nick_name": {"type": "string", "description": "账户昵称"},
                "request_id": {"type": "string", "description": "请求ID（确认收款用）"},
                "deposit_id": {"type": "string", "description": "收款ID"},
                "action_type": {"type": "string", "enum": ["PROCESS", "REJECT"], "description": "处理动作"},
            },
            "required": ["action"],
        },
    },
    "lianlian_contacts": {
        "description": "连连联系人管理：银行账户收款人和连连网络收款人的创建、查询、删除，以及签约协议",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["create_bank", "list_bank", "get_bank", "delete_bank", "get_bank_by_mid", "delete_bank_by_mid", "sign_agreement", "list_network", "get_network", "delete_network", "get_network_by_mid", "delete_network_by_mid"], "description": "操作类型"},
                "contact_id": {"type": "string", "description": "联系人ID"},
                "merchant_client_id": {"type": "string", "description": "外部商户ID"},
                "email": {"type": "string", "description": "邮箱"},
                "nickname": {"type": "string", "description": "昵称"},
                "bank_country_code": {"type": "string", "description": "银行所在国家"},
                "account_number": {"type": "string", "description": "银行账号"},
                "account_currency": {"type": "string", "description": "账户币种"},
                "swift_code": {"type": "string", "description": "SWIFT代码"},
                "account_holder_name": {"type": "string", "description": "账户持有人"},
            },
            "required": ["action"],
        },
    },
    "lianlian_payer": {
        "description": "连连付款人管理：创建、查询、删除付款人信息",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["create", "get", "delete", "get_by_mid", "delete_by_mid", "list"], "description": "操作类型"},
                "payer_id": {"type": "string", "description": "付款人ID"},
                "merchant_client_id": {"type": "string", "description": "外部商户ID"},
                "payer_type": {"type": "string", "enum": ["CORPORATE", "INDIVIDUAL"], "description": "付款人类型"},
                "payer_name": {"type": "string", "description": "付款人名称"},
                "country_code": {"type": "string", "description": "国家代码"},
            },
            "required": ["action"],
        },
    },
    "lianlian_beneficiary": {
        "description": "连连收款人管理：创建、连接、查询、删除收款人/受益人",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["connect", "create", "get", "delete", "list", "get_by_mid", "delete_by_mid"], "description": "操作类型"},
                "beneficiary_id": {"type": "string", "description": "收款人ID"},
                "merchant_client_id": {"type": "string", "description": "外部商户ID"},
                "beneficiary_type": {"type": "string", "enum": ["BANK_ACCOUNT", "LIANLIAN_ACCOUNT"], "description": "收款人类型"},
                "entity_type": {"type": "string", "enum": ["CORPORATE", "INDIVIDUAL"], "description": "实体类型"},
                "country_code": {"type": "string", "description": "国家代码"},
                "merchant_client_name": {"type": "string", "description": "商户名称"},
            },
            "required": ["action"],
        },
    },
    "lianlian_payout": {
        "description": "连连付款操作：创建付款交易、查询付款状态、锁定汇率",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["create", "query", "lock_fx"], "description": "操作类型：create=创建付款, query=查询付款, lock_fx=锁定汇率"},
                "request_id": {"type": "string", "description": "付款请求ID（查询时必填）"},
                "payee_id": {"type": "string", "description": "收款人ID"},
                "source_currency": {"type": "string", "description": "源币种"},
                "source_amount": {"type": "string", "description": "源金额"},
                "target_currency": {"type": "string", "description": "目标币种"},
                "target_amount": {"type": "string", "description": "目标金额"},
                "reference": {"type": "string", "description": "业务参考号"},
                "sell_currency": {"type": "string", "description": "卖出币种（锁汇用）"},
                "buy_currency": {"type": "string", "description": "买入币种（锁汇用）"},
            },
            "required": ["action"],
        },
    },
    "lianlian_withdraw": {
        "description": "连连提现操作：发起提现到银行账户、查询提现状态",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["create", "query"], "description": "操作类型：create=发起提现, query=查询提现"},
                "request_id": {"type": "string", "description": "提现请求ID（查询时必填）"},
                "beneficiary_id": {"type": "string", "description": "收款人ID"},
                "withdraw_currency": {"type": "string", "description": "提现币种"},
                "withdraw_amount": {"type": "string", "description": "提现金额"},
                "reference": {"type": "string", "description": "业务参考号"},
            },
            "required": ["action"],
        },
    },
    "lianlian_estimate": {
        "description": "连连费用试算：计算付款/提现的汇率、手续费和到账金额",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["calculate"], "description": "操作类型"},
                "transaction_type": {"type": "string", "description": "交易类型：WITHDRAW/PAYOUT"},
                "pay_currency": {"type": "string", "description": "付款币种，如 USD"},
                "pay_amount": {"type": "string", "description": "付款金额"},
                "send_currency": {"type": "string", "description": "到账币种，如 CNY"},
                "send_amount": {"type": "string", "description": "到账金额（与pay_amount二选一）"},
            },
            "required": ["action"],
        },
    },
    "lianlian_payment": {
        "description": "连连支付操作：创建支付链接、查询支付状态、取消支付、发起退款、查询退款",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["create_url", "query", "cancel", "create_refund", "query_refund"], "description": "操作类型"},
                "request_id": {"type": "string", "description": "请求ID"},
                "amount": {"type": "string", "description": "金额"},
                "currency": {"type": "string", "description": "币种"},
                "purpose": {"type": "string", "description": "用途说明"},
                "reference": {"type": "string", "description": "业务参考号"},
                "return_url": {"type": "string", "description": "回调URL"},
                "request_payment_id": {"type": "string", "description": "原支付ID（退款用）"},
                "send_currency": {"type": "string", "description": "退款币种"},
                "send_amount": {"type": "string", "description": "退款金额"},
            },
            "required": ["action"],
        },
    },
    "lianlian_card": {
        "description": "连连虚拟信用卡：开通服务、申请卡片、设置限额、注销、查询卡片详情/授权/结算记录",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["open_service", "apply", "set_limits", "cancel", "list", "details", "sensitive_details", "sensitive_url", "authorizations", "settlements"], "description": "操作类型"},
                "card_id": {"type": "string", "description": "卡片ID"},
                "card_name": {"type": "string", "description": "卡片名称"},
                "contact_email": {"type": "string", "description": "联系邮箱"},
                "currency": {"type": "string", "description": "币种"},
                "per_transaction_limit": {"type": "string", "description": "单笔限额"},
                "daily_limit": {"type": "string", "description": "日限额"},
                "monthly_limit": {"type": "string", "description": "月限额"},
                "accumulated_spend_limit": {"type": "string", "description": "累计限额"},
            },
            "required": ["action"],
        },
    },
    "lianlian_transaction": {
        "description": "连连账户交易流水查询：查询连连钱包内的所有资金变动记录（付款/收款/提现/退款），支持按类型、状态、币种筛选",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["query"], "description": "操作类型"},
                "type": {"type": "string", "enum": ["PAYOUT", "RECEIVING", "WITHDRAW", "REFUND"], "description": "交易类型筛选"},
                "status": {"type": "string", "enum": ["PROCESSING", "SUCCESS", "FAILED"], "description": "状态筛选"},
                "currency": {"type": "string", "description": "币种筛选"},
                "page": {"type": "integer", "description": "页码，从0开始"},
                "page_size": {"type": "integer", "description": "每页条数，默认20"},
            },
            "required": ["action"],
        },
    },
    "lianlian_settlement": {
        "description": "连连收单结算：创建收单支付、取消支付、查询支付、发起退款、查询退款、对账报表",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["create_payment", "cancel_payment", "query_payment", "create_refund", "query_refund", "report"], "description": "操作类型"},
                "request_id": {"type": "string", "description": "请求ID"},
                "business_order_id": {"type": "string", "description": "业务订单号"},
                "amount": {"type": "string", "description": "金额"},
                "currency": {"type": "string", "description": "币种"},
                "return_url": {"type": "string", "description": "回调URL"},
                "request_payment_id": {"type": "string", "description": "原支付ID（退款用）"},
                "send_currency": {"type": "string", "description": "退款币种"},
                "send_amount": {"type": "string", "description": "退款金额"},
                "reference": {"type": "string", "description": "参考号"},
                "page": {"type": "integer", "description": "页码"},
                "page_size": {"type": "integer", "description": "每页条数"},
            },
            "required": ["action"],
        },
    },
}
