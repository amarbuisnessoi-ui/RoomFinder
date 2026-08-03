def calculate_commission(price):

    commission = price * 0.10

    owner_amount = price - commission

    return {
        "commission": commission,
        "owner_amount": owner_amount
    }