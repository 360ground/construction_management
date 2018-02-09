# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	columns = ["Project", "Equipment Type", "Qty"]
	data = frappe.db.sql("""
		SELECT `tabConstruction Project`.name,`tabEquipment Activity Planning`.equipment_type, count(*) as Qty
		FROM `tabConstruction Project`
		INNER JOIN `tabActivity Planning`
		on `tabConstruction Project`.name=`tabActivity Planning`.project
		INNER JOIN `tabEquipment Activity Planning`
		ON `tabActivity Planning`.name=`tabEquipment Activity Planning`.parent
		WHERE project="Sample Proj"
		GROUP BY `tabEquipment Activity Planning`.equipment_type
	""");
	return columns, data
