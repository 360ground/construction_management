# -*- coding: utf-8 -*-
# Copyright (c) 2018, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document
from frappe.desk.notifications import clear_doctype_notifications

class EquipmentRequest(Document):

	def update_status(self, status):
		self.check_modified_date()
		self.set_status(update=True, status=status)
		# self.update_requested_qty()
		# self.update_ordered_qty()
		self.notify_update()
		clear_doctype_notifications(self)
