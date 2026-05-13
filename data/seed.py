"""将 Mock 数据导入 MySQL 数据库"""
import json
from data.mock import MockDataStore
from data.database import get_cursor


def seed_transactions():
    store = MockDataStore()
    with get_cursor() as cursor:
        cursor.execute("DELETE FROM transactions")
        for t in store.transactions:
            cursor.execute(
                """INSERT INTO transactions
                (id, platform, store_name, currency, amount, fee, net_amount, status, order_count, expected_date, actual_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (t.id, t.platform.value, t.store_name, t.currency, t.amount,
                 t.fee, t.net_amount, t.status.value, t.order_count,
                 t.expected_date, t.actual_date),
            )
    print(f"  transactions: {len(store.transactions)} rows")


def seed_balances():
    store = MockDataStore()
    with get_cursor() as cursor:
        cursor.execute("DELETE FROM wallet_balances")
        for b in store.balances:
            cursor.execute(
                """INSERT INTO wallet_balances (currency, available, frozen, pending)
                VALUES (%s, %s, %s, %s)""",
                (b.currency, b.available, b.frozen, b.pending),
            )
    print(f"  wallet_balances: {len(store.balances)} rows")


def seed_exchange_rates():
    store = MockDataStore()
    with get_cursor() as cursor:
        cursor.execute("DELETE FROM exchange_rates")
        for r in store.exchange_rates:
            cursor.execute(
                """INSERT INTO exchange_rates (currency_pair, rate, trend, source, recorded_at)
                VALUES (%s, %s, %s, %s, %s)""",
                (r.currency_pair, r.rate, r.trend.value, "mock", r.timestamp),
            )
    print(f"  exchange_rates: {len(store.exchange_rates)} rows")


def seed_user_profile():
    profiles = [
        ("exchange_preference", "结汇风格偏好", "保守型，倾向分批结汇，单次不超过60%"),
        ("store_scale", "店铺经营规模", "小卖家，月销约2-3万美元，单平台经营"),
        ("cash_cycle", "资金周转需求", "短周期，每月15号需付供应商货款"),
        ("preferred_currencies", "关注的结算币种", "主要关注USD，偶尔关注EUR"),
        ("platforms", "使用的电商平台", "Amazon US为主力店铺，Shopee MY为测试站点"),
        ("target_rates", "设定的目标汇率", "USD/CNY 目标 7.30"),
        ("main_category", "主营品类", "3C电子产品"),
    ]
    with get_cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profile (
                id INT AUTO_INCREMENT PRIMARY KEY,
                key_name VARCHAR(64) NOT NULL,
                label VARCHAR(32) NOT NULL,
                value TEXT NOT NULL,
                source TEXT,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                history JSON,
                UNIQUE KEY uk_key (key_name)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        cursor.execute("DELETE FROM user_profile")
        for key, label, value in profiles:
            cursor.execute(
                """INSERT INTO user_profile (key_name, label, value, source, history)
                VALUES (%s, %s, %s, %s, %s)""",
                (key, label, value, "seed data", "[]"),
            )
    print(f"  user_profile: {len(profiles)} rows")


def seed_all():
    print("Seeding database...")
    seed_transactions()
    seed_balances()
    seed_exchange_rates()
    seed_user_profile()
    print("Done!")


if __name__ == "__main__":
    seed_all()
