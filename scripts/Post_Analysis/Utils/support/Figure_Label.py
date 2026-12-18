

def generate_figure_orders(num_labels):
    """Generate figure orders in alphabetical order (A, B, ..., Z, AA, AB, ...)."""
    orders = []
    for i in range(num_labels):
        label = ""
        n = i
        while n >= 0:
            label = chr(n % 26 + ord('A')) + label # if you want small letters, use ord('a')
            n = n // 26 - 1
        orders.append(label)
    return orders

    