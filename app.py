import streamlit as st
import time
import json
from pathlib import Path

st.set_page_config(
    page_title="Smart Coffee Kiosk", 
    page_icon="☕", 
    layout="centered",
    initial_sidebar_state="collapsed"
    )

st.title("Smart Coffee Kiosk")

inventory_file = Path("inventory.json")
orders_file = Path("orders.json")

if inventory_file.exists():
    with open(inventory_file, "r") as f:
        inventory = json.load(f)
else:
    inventory = []

if orders_file.exists():
    with open(orders_file, "r") as f:
        orders = json.load(f)
else:
    orders = []


tab1, tab2, tab3, tab4 = st.tabs(["Place Order", "View Inventory", "Restock", "Manage Orders"])

#1.  **Place Order** (Create)
with tab1:
    st.markdown("## Place Your Order")

    order_type = st.radio("What would you like to order?", ["Drink", "Baked Good"])

    drink_names = ["Espresso", "Latte", "Cold Brew", "Mocha"]

    if order_type == "Drink":
        options = [item["name"] for item in inventory if item["name"] in drink_names]
    else:
        options = [item["name"] for item in inventory if item["name"] not in drink_names]

    if options:
        with st.container():
            st.subheader("Order Details")
            selected_item = st.selectbox("What would you like to order?", options)
            quantity = st.number_input("Quantity", min_value=1, step=1)
            customer_name = st.text_input("Customer Name", placeholder="ex: Alice Liu")

        if st.button("Place Order",use_container_width=True, disabled=False):
            with st.spinner("Placing your order!"):
                time.sleep(5)
            if customer_name == "":
                st.error("Please enter a customer name.")
            else:
                selected_inventory_item = None

                for item in inventory:
                    if item["name"] == selected_item:
                        selected_inventory_item = item

                if selected_inventory_item is not None:
                    if quantity <= selected_inventory_item["stock"]:
                        selected_inventory_item["stock"] = selected_inventory_item["stock"] - quantity
                        total_price = selected_inventory_item["price"] * quantity

                        order = {
                            "order_id": len(orders) + 1,
                            "customer": customer_name,
                            "item": selected_item,
                            "quantity": quantity,
                            "total": total_price,
                            "status": "Placed"
                        }

                        orders.append(order)

                        with open(inventory_file, "w") as f:
                            json.dump(inventory, f, indent=4)

                        with open(orders_file, "w") as f:
                            json.dump(orders, f, indent=4)

                        st.success("Order placed successfully!")

                        with st.expander("View Receipt"):
                            st.write("Order ID:", order["order_id"])
                            st.write("Customer:", order["customer"])
                            st.write("Item:", order["item"])
                            st.write("Quantity:", order["quantity"])
                            st.write("Total: $" + format(order["total"], ".2f"))
                            st.write("Status:", order["status"])
                    else:
                        st.error("Out of Stock")
    else:
        st.warning("No items available in this category.")

#2.  **View Inventory** (Read)
with tab2:
    st.markdown("# View Inventory")

    option = st.radio("View/Search", ["View", "Search"], horizontal=True)

    total_items_in_stock = 0
    for item in inventory:
        total_items_in_stock += item["stock"]

    st.metric("Total Items in Stock", total_items_in_stock)

    if option == "View":
        st.dataframe(inventory, use_container_width=True)

    else:
        search_name = st.text_input("Search item name", placeholder="ex. Latte")

        filtered_items = []
        for item in inventory:
            if search_name.lower() in item["name"].lower():
                filtered_items.append(item)

        if not filtered_items:
            st.warning("No item found")
        else:
            st.dataframe(filtered_items, use_container_width=True)

            for item in filtered_items:
                with st.expander(f"{item['name']} Details", expanded=False):
                    st.markdown(f"### Name: {item['name']}")
                    st.markdown(f"Price: ${item['price']}")
                    st.markdown(f"Stock: {item['stock']}")

                    if item["stock"] < 10:
                        st.error("Low Stock Warning")

#3.  **Restock** (Update)
with tab3:
    st.markdown("# Restock Inventory")

    titles = []
    for item in inventory:
        titles.append(item["name"])

    selected_item_name = st.selectbox("Select an item", titles, key="restock_item")

    selected_inventory_item = {}
    for item in inventory:
        if item["name"] == selected_item_name:
            selected_inventory_item = item
            break

    added_stock = st.number_input(
        "Add Stock Amount",
        min_value=1,
        step=1,
        key=f"restock_stock_{selected_inventory_item['id']}"
    )

    update_btn = st.button(
        "Update Stock",
        key="btn_update_stock",
        use_container_width=True,
        type="primary"
    )

    if update_btn:
        with st.spinner("Updating stock..."):
            time.sleep(2)

            selected_inventory_item["stock"] += added_stock

            with open(inventory_file, "w") as f:
                json.dump(inventory, f, indent=4)

            st.success("Stock updated!")
            time.sleep(1)
            st.rerun()

#4.  **Manage Orders** (Delete/Cancel)
with tab4:
    st.markdown("# Manage Orders")

    if not orders:
        st.warning("No orders found")
    else:
        st.dataframe(orders, use_container_width=True)

        active_order_ids = []
        for order in orders:
            if order["status"] == "Placed":
                active_order_ids.append(order["order_id"])

        if not active_order_ids:
            st.info("No active orders to cancel")
        else:
            selected_order_id = st.selectbox("Select Order ID", active_order_ids)

            selected_order = {}
            for order in orders:
                if order["order_id"] == selected_order_id:
                    selected_order = order
                    break

            with st.expander("Order Details", expanded=True):
                st.markdown(f"### Order ID: {selected_order['order_id']}")
                st.markdown(f"Customer: {selected_order['customer']}")
                st.markdown(f"Item: {selected_order['item']}")
                st.markdown(f"Quantity: {selected_order['quantity']}")
                st.markdown(f"Total: ${selected_order['total']:.2f}")
                st.markdown(f"Status: **{selected_order['status']}**")

            cancel_btn = st.button("Cancel Order", use_container_width=True)

            if cancel_btn:
                with st.spinner("Cancelling order..."):
                    time.sleep(2)

                    for item in inventory:
                        if item["name"] == selected_order["item"]:
                            item["stock"] += selected_order["quantity"]
                            break

                    selected_order["status"] = "Cancelled"

                    with open(inventory_file, "w") as f:
                        json.dump(inventory, f, indent=4)

                    with open(orders_file, "w") as f:
                        json.dump(orders, f, indent=4)

                    st.success("Order Cancelled and Stock Refunded")
                    time.sleep(1)
                    st.rerun()


with st.sidebar:
    st.markdown("Coffee Kiosk Menu")
    if st.button("Refresh App", type="primary", use_container_width=True):
        st.success("App refreshed!")
        time.sleep(1)
        st.rerun()