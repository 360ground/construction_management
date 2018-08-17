# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def execute(filters=None):
	columns, data = [], []
	return columns, data


def get_columns():
 columns = [
  _("Project") + ":Construction Project/:100",
  _("Plate") + ":Link/Equipment Profile:100",
  _("Equipment") + ":Equipment Profile:50",
  _("Activity Name") + ":Activity Planning:100",
  _("Rate Price") + "::50" # _("Maintenance serial number") + ":data:100",
  _("Machine Idle Hr") + "::50" # _("Maintenance serial number") + ":data:100",
  _("Machine Working Hr") + "::50" # _("Maintenance serial number") + ":data:100",
  _("Machine Down Hr") + "::50" # _("Maintenance serial number") + ":data:100",
  _("Total Price") + "::50" # _("Maintenance serial number") + ":data:100",
 ]
