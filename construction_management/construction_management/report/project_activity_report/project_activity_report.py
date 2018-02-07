# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	
	data = []

	daily_entry = frappe.db.get("Daily Activity", {"date": filters.date, "project": filters.project})

	columns = ["Activity",	"Unit",	"Contract Amount",	"Planned Previous",	"Planned {}".format(filters.date),	"Planned Todate",	"Executed Previous",	"Executed {}".format(filters.date),	"Executed Todate",	"Evaluation Previous",	"Evaluation {}".format(filters.date),	"Evaluation Todate",	"Income",	"Expense",	"Profit"]

	return columns, data
