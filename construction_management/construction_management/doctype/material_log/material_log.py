# -*- coding: utf-8 -*-
# Copyright (c) 2018, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import _, msgprint
from frappe.model.document import Document
import json

from typing import List


class MaterialLog(Document):
    def create_stock_entries(self, document: List[Document], qtyfield: str, itemfield: str):
        returnables = []
        for doc in document:
            unit = doc.get("unit")
            item = doc.get(itemfield)
            qty = float(doc.get(qtyfield))
            returnables += [{
                "item_code": item,
                "uom": unit,
                "s_warehouse": self.get("project_warehouse"),
                "qty": qty,
                "conversion_factor": float(1)
            }]
        return returnables

    def submit(self):
        super(Document).submit()
        material_log = self.get("materials")
        fuel_log = self.get("fuel_log_table")
        items = []
        items += self.create_stock_entries(material_log, "qty", "item")
        items += self.create_stock_entries(fuel_log, "qty", "fuel_item")
        warehouse = frappe.db.get_value('Warehouse', self.get("project_warehouse"), ['company'], as_dict=1)
        transaction = frappe.new_doc("Stock Entry")
        transaction.stock_entry_type = "Material Issue"
        for appendable in items:
            transaction.append("items", appendable)
        transaction.company = warehouse.company
        transaction.title = "Material Issue - " + self.name
        transaction.insert()
        transaction.submit()
