# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	columns = ["Project", "Equipment Type", "Qty"]
	data = frappe.db.sql("""
		SELECT project,equipment_type, count(*) AS qty FROM `tabEquipment Movement`
		LEFT JOIN `tabEquipment Profile`
		ON `tabEquipment Profile`.plate = `tabEquipment Movement`.plate
		WHERE project = IFNULL(%(project)s, project LIKE '') AND
			  equipment_type = IFNULL(%(equipment_type)s, equipment_type LIKE '')
		GROUP BY equipment_type
	""", {"project":filters.project, "equipment_type": filters.equipment_type});
	return columns, data
