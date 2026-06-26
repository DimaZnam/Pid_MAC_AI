def set_object_names_recursive(layout, prefix=""):
    """
    Автоматически присваивает objectName всем виджетам в layout
    и вешает tooltip по имени.
    """
    for i in range(layout.count()):
        item = layout.itemAt(i)

        widget = item.widget()
        if widget and widget.objectName() == "":
            widget.setObjectName(f"{prefix}widget_{i}")
            widget.setToolTip(f"Виджет: {widget.objectName()}")

        child_layout = item.layout()
        if child_layout:
            set_object_names_recursive(child_layout, prefix=f"{prefix}layout_{i}_")