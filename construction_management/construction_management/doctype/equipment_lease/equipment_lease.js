// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Equipment Lease", "equipment_request", function (frm) {
  if ((frm.doc.equipment_request || "").length > 0) {
    frappe.call({
    method: "frappe.client.get",
    args: {
      doctype: "New Equipment Request",
      name: frm.doc.equipment_request,
    },
    callback: function (data) {
      frappe.model.set_value(
        frm.doctype,
        frm.docname,
        "project",
        data.message.project
      );
      frappe.model.set_value(
        frm.doctype,
        frm.docname,
        "quantity",
        data.message.qty
      );
      frappe.model.set_value(
        frm.doctype,
        frm.docname,
        "urgency",
        data.message.urgency
      );
      frappe.model.set_value(
        frm.doctype,
        frm.docname,
        "equi_type",
        data.message.equipment_type
      );
      frappe.model.set_value(
        frm.doctype,
        frm.docname,
        "approved",
        data.message.approved_by
      );
    },
  });
  }
  
});

