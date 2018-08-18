# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
import erpnext
from frappe import _
from frappe.utils import flt,cstr
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions

def execute(filters=None):
	columns, data = [], []
	columns=get_columns()

	data  = frappe.db.sql("""
		SELECT `tabActivity Planning`.project, `tabActivity Planning`.name, 
		`tabActivity Planning`.contract_amount, `tabActivity Planning`.actual_price, 
		`tabActivity Planning`.variance FROM `tabActivity Planning`  
		WHERE 
			project = IFNULL(%(project)s, project LIKE '') 
		 AND
			name = IFNULL(%(name)s, name LIKE'')"""
		,{"project":filters.project, "name": filters.name}, as_list=1)
	return columns, data


def get_columns():
	columns = [
		_("Project") + ":Link/Construction Project:100",
		_("Activity Planning") + ":Link/Activity Planning:100",
		_("Estimated Expense") + ":data:50", 
		_("Actual Expense") + ":data:100",
		_("Expense Variance") + ":data:50",
		_("Estimated Income") + ":data:100",
		_("Actual Income") + ":data:50",
		_("Income Variance") + ":data:50"
	]

	
	return columns



def add_total_row(columns, result):
	total_row = [""]*len(columns)
	for row in result:
		for i, col in enumerate(columns):
			if isinstance(row[i], long) or isinstance(row[i], float):
				total_row[i] = flt(total_row[i]) + flt(row[i])

	
	total_row[0] = "Total"

	result.append(total_row)
	return result	