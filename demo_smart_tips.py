#!/usr/bin/env python3
"""
Demonstration of Smart Tips feature
This script simulates different budget scenarios and shows the smart tips
"""

import json
import os

def load_json(filename, default):
    if not os.path.exists(filename):
        return default
    with open(filename, 'r') as f:
        try:
            return json.load(f)
        except Exception:
            return default

def save_json(filename, data):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

def get_budget_percentage(budget, total_spent):
    """Calculate the percentage of budget spent"""
    if budget == 0:
        return 0
    return min((total_spent / budget) * 100, 100)

def get_smart_tip(percentage):
    """Get smart tip based on budget percentage"""
    if percentage <= 10:
        return "Just getting started — plenty of budget left. Keep things steady."
    elif percentage <= 20:
        return "Off to a good start. No stress, but maybe hold back on impulse buys."
    elif percentage <= 30:
        return "You're doing fine. This is a good point to glance over what you've spent so far."
    elif percentage <= 40:
        return "Almost halfway. Ask yourself if anything you're spending on can wait."
    elif percentage <= 50:
        return "Half your budget's gone — not bad, but now's a smart time to slow it down."
    elif percentage <= 60:
        return "You're getting into the heavier zone. Try to stick to essentials."
    elif percentage <= 70:
        return "Budget's getting tight. Think twice before spending on anything extra."
    elif percentage <= 80:
        return "Careful now. It's probably a good idea to stop and reassess things."
    elif percentage <= 90:
        return "You're nearly maxed out. Only spend if it's absolutely necessary."
    else:
        return "You've exceeded your budget! Time to review your spending habits."

def demo_smart_tips():
    """Demonstrate smart tips with realistic budget scenarios"""
    
    # Test user data
    test_user = "demo_user"
    DATA_FILE = 'data.json'
    
    # Load existing data or create new
    data = load_json(DATA_FILE, {})
    if test_user not in data:
        data[test_user] = {'budget': 0, 'expenses': []}
    
    print("🎯 Smart Tips Feature Demonstration")
    print("=" * 60)
    print("This demo shows how smart tips change based on budget usage")
    print()
    
    # Scenario 1: Starting with a budget
    print("📋 Scenario 1: Setting up a budget")
    print("-" * 40)
    budget = 1000
    data[test_user]['budget'] = budget
    data[test_user]['expenses'] = []
    save_json(DATA_FILE, data)
    
    total_spent = sum(exp['amount'] for exp in data[test_user]['expenses'])
    percentage = get_budget_percentage(budget, total_spent)
    tip = get_smart_tip(percentage)
    
    print(f"Budget: ${budget}")
    print(f"Spent: ${total_spent}")
    print(f"Percentage: {percentage:.1f}%")
    print(f"Smart Tip: {tip}")
    print()
    
    # Scenario 2: Adding some expenses
    print("📋 Scenario 2: Adding some expenses")
    print("-" * 40)
    expenses = [
        {'amount': 50, 'category': 'Food', 'note': 'Groceries'},
        {'amount': 30, 'category': 'Transport', 'note': 'Gas'},
        {'amount': 100, 'category': 'Bills', 'note': 'Electricity'}
    ]
    data[test_user]['expenses'] = expenses
    save_json(DATA_FILE, data)
    
    total_spent = sum(exp['amount'] for exp in data[test_user]['expenses'])
    percentage = get_budget_percentage(budget, total_spent)
    tip = get_smart_tip(percentage)
    
    print(f"Budget: ${budget}")
    print(f"Spent: ${total_spent}")
    print(f"Percentage: {percentage:.1f}%")
    print(f"Smart Tip: {tip}")
    print()
    
    # Scenario 3: More expenses - approaching 50%
    print("📋 Scenario 3: Approaching 50% of budget")
    print("-" * 40)
    additional_expenses = [
        {'amount': 150, 'category': 'Shopping', 'note': 'Clothes'},
        {'amount': 80, 'category': 'Food', 'note': 'Restaurant'},
        {'amount': 40, 'category': 'Transport', 'note': 'Uber'}
    ]
    data[test_user]['expenses'].extend(additional_expenses)
    save_json(DATA_FILE, data)
    
    total_spent = sum(exp['amount'] for exp in data[test_user]['expenses'])
    percentage = get_budget_percentage(budget, total_spent)
    tip = get_smart_tip(percentage)
    
    print(f"Budget: ${budget}")
    print(f"Spent: ${total_spent}")
    print(f"Percentage: {percentage:.1f}%")
    print(f"Smart Tip: {tip}")
    print()
    
    # Scenario 4: High spending - over 80%
    print("📋 Scenario 4: High spending - over 80%")
    print("-" * 40)
    more_expenses = [
        {'amount': 200, 'category': 'Shopping', 'note': 'Electronics'},
        {'amount': 120, 'category': 'Bills', 'note': 'Internet'},
        {'amount': 60, 'category': 'Food', 'note': 'Takeout'}
    ]
    data[test_user]['expenses'].extend(more_expenses)
    save_json(DATA_FILE, data)
    
    total_spent = sum(exp['amount'] for exp in data[test_user]['expenses'])
    percentage = get_budget_percentage(budget, total_spent)
    tip = get_smart_tip(percentage)
    
    print(f"Budget: ${budget}")
    print(f"Spent: ${total_spent}")
    print(f"Percentage: {percentage:.1f}%")
    print(f"Smart Tip: {tip}")
    print()
    
    # Scenario 5: Over budget
    print("📋 Scenario 5: Over budget")
    print("-" * 40)
    over_budget_expenses = [
        {'amount': 150, 'category': 'Shopping', 'note': 'Furniture'},
        {'amount': 80, 'category': 'Food', 'note': 'Party supplies'}
    ]
    data[test_user]['expenses'].extend(over_budget_expenses)
    save_json(DATA_FILE, data)
    
    total_spent = sum(exp['amount'] for exp in data[test_user]['expenses'])
    percentage = get_budget_percentage(budget, total_spent)
    tip = get_smart_tip(percentage)
    
    print(f"Budget: ${budget}")
    print(f"Spent: ${total_spent}")
    print(f"Percentage: {percentage:.1f}%")
    print(f"Smart Tip: {tip}")
    print()
    
    print("✅ Smart Tips demonstration completed!")
    print("💡 The tips automatically update as you add expenses in the app")
    print("🎯 Each tip provides relevant advice based on your spending percentage")

if __name__ == "__main__":
    demo_smart_tips() 