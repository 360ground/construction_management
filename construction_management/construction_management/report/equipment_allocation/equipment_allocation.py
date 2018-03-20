# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	columns = ["Project","Equipment Type", "Plate", "Owner", "Maintenance Type"]
	data = frappe.db.sql("""
		SELECT project,equipment_type, `tabEquipment Profile`.plate,`tabEquipment Profile`.owner,maintenance_type FROM `tabEquipment Movement`
		LEFT JOIN `tabEquipment Profile`
		ON `tabEquipment Profile`.plate = `tabEquipment Movement`.plate
		LEFT JOIN `tabRepair Request`
		ON `tabRepair Request`.plate_number = `tabEquipment Movement`.plate
		AND `tabRepair Request`.document_status != 'repaired'
		WHERE project = IFNULL(%(project)s, project LIKE '') AND
			  equipment_type = IFNULL(%(equipment_type)s, equipment_type LIKE '')"""
	    ,{"project":filters.project, "equipment_type": filters.equipment_type})
	return columns, data
