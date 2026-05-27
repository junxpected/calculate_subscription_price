import pytest
import sys



def calculate_subscription_price(plan, duration_months, promo_code=None, region='US'):
    """
    Функція розрахунку вартості підписки.
    Містить навмисну помилку в межах знижок для демонстрації роботи тестів.
    """
    if not isinstance(duration_months, int):
        raise TypeError("Duration months must be an integer")
        
    plans_prices = {'Silver': 10, 'Gold': 20, 'Platinum': 50}
    if plan not in plans_prices:
        raise ValueError(f"Unknown plan: {plan}")
        
    if duration_months < 1 or duration_months > 12:
        raise ValueError("Duration must be between 1 and 12 months")
        
    tax_rates = {'US': 0.0, 'UA': 0.20, 'EU': 0.25}
    if region not in tax_rates:
        raise ValueError(f"Unsupported region: {region}")
        
    # Розрахунок базової ціни
    base_price = plans_prices[plan] * duration_months
    
    # Визначення знижки за тривалість
    # ДЕФЕКТ: Замість ">= 6" написано "> 6". Через це 6 місяців порахує без знижки!
    duration_discount = 0.0
    if duration_months >= 12:
        duration_discount = 0.20
    elif duration_months >= 6:
        duration_discount = 0.10
        
    price_after_duration = base_price * (1 - duration_discount)
    
    # Застосування промокодів
    promo_discount = 0.0
    if promo_code == 'SAVE15':
        promo_discount = 0.15
    elif promo_code == 'HALFPRICE':
        if plan == 'Silver':
            promo_discount = 0.50
        
    price_after_promo = price_after_duration * (1 - promo_discount)
    
    # Фінальна ціна з податком
    final_price = price_after_promo * (1 + tax_rates[region])
    
    return round(final_price, 2)


# =====================================================================
# АВТОМАТИЗОВАНІ ТЕСТИ (PyTest)
# =====================================================================

# Позитивні сценарії (Happy Path)
@pytest.mark.parametrize("plan, duration, promo, region, expected", [
    ('Silver', 1, None, 'US', 10.00),         # Базовий розрахунок
    ('Gold', 3, None, 'US', 60.00),           # Без знижок
    ('Gold', 12, None, 'US', 192.00),         # Річна знижка 20%
    ('Silver', 1, 'SAVE15', 'US', 8.50),      # Промокод 15%
    ('Silver', 2, 'HALFPRICE', 'US', 10.00),  # Спеціальний промокод для Silver
    ('Gold', 1, 'HALFPRICE', 'US', 20.00),    # Ігнорування промокоду на Gold
    ('Gold', 1, None, 'UA', 24.00),           # ПДВ України
])
def test_positive_cases(plan, duration, promo, region, expected):
    assert calculate_subscription_price(plan, duration, promo, region) == expected

# Крайове значення, яке виявить баг (6 місяців підписки)
def test_edge_case_6_months():
    # Очікуємо знижку 10%: 50 * 6 = 300 -> мінус 10% = 270.00
    assert calculate_subscription_price('Platinum', 6, None, 'US') == 270.00

# Негативні тести (Перевірка обробки помилок)
def test_negative_invalid_duration():
    with pytest.raises(ValueError):
        calculate_subscription_price('Silver', 0)

def test_negative_invalid_plan():
    with pytest.raises(ValueError):
        calculate_subscription_price('Bronze', 1)


# =====================================================================
# ДЕМОНСТРАЦІЙНИЙ ЗАПУСК (Консольний інтерфейс)
# =====================================================================
if __name__ == "__main__":
    print("-" * 50)
    print("  СТУДЕНТСЬКА ПРОГРАМА РОЗРАХУНКУ ВАРТОСТІ ПІДПИСКИ")
    print("-" * 50)
    try:
        # Емуляція звичайного роззрахунку
        res = calculate_subscription_price('Gold', 3, promo_code=None, region='UA')
        print(f"Успішний тест розрахунку (Gold, 3 міс, UA): ${res}")
        
        print("\nЗапуск функції з крайовим значенням (Platinum, 6 міс)...")
        res_edge = calculate_subscription_price('Platinum', 6, None, 'US')
        print(f"Результат програми: ${res_edge} (Очікувалось: $270.00)")
        
    except Exception as e:
        print(f"Помилка виконання: {e}")
    print("-" * 50)
    print("Щоб запустити повні автотести, виконайте команду: pytest subscription.py")
    print("-" * 50)
