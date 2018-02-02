# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

from frappe import msgprint, _

def execute(filters=None):

	data =[]

	if not filters.get("equipment_type"): msgprint(_("Please select Equipment Type first"), raise_exception=2)

	data = frappe.db.sql("SELECT `Model`,`Supplier`  FROM `tabEquipment Profile`")

	columns = ["Project", "Equipment Type", "Plate", "Owner", "Current Activity", "Status", "Driver", "Garage", "Insurance", "Total Loss", "Comments"]

	return columns, data
