// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Fuel Log Entry", {
  plate: function (frm) {
    frappe.call({
      method: "frappe.client.get",
      args: {
        doctype: "Equipment Profile",
        name: frm.doc.plate,
      },
      callback: function (data) {
        if (data) {
          frappe.call({
            method: "frappe.client.get",
            args: {
              doctype: "Model",
              name: data.message.model,
            },
            callback: function (data) {
              if (data) {
                frappe.call({
                  method: "frappe.client.get",
                  args: {
                    doctype: "Equipment Type",
                    name: data.message.equipment_type,
                  },
                  callback: function (data) {
                    if (data) {
                      if (data.message)
						if(data.message.unit)
							cur_frm.set_value("unit", data.message.unit);
                    }
                  },
                });
              }
            },
          });
        }
      },
    });
  },
});

frappe.ui.form.on("Fuel Log Entry", "on_submit", function (frm, cdt, cdn) {
  //    alert("On submit");
});

