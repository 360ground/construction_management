// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt


frappe.ui.form.on("Fuel Log Entry", "validate", function (frm) {
  if (parseInt(frm.doc.odometer_reading_engine_hour) < parseInt(frm.doc.previous_reading)) {
    msgprint(__("Current odometer reading should be greater than the previous."));
    validated = false;
    return;
  }
})



frappe.ui.form.on("Fuel Log Entry", {
  plate: function (frm) {
    
    if ((frm.doc.plate || "").length > 0) {
        frappe.call({
      method: "frappe.client.get",
      args: {
        doctype: "Equipment Profile",
        name: frm.doc.plate,
      },
      callback: function (data) {
        if (data) {
          if ((data.message.model || "").length > 0) {
            frappe.call({
            method: "frappe.client.get",
            args: {
              doctype: "Model",
              name: data.message.model,
            },
            callback: function (data) {
              if (data) {
                if ((data.message.equipment_type || "").length > 0) {
                  frappe.call({
                  method: "frappe.client.get",
                  args: {
                    doctype: "Equipment Type",
                    name: data.message.equipment_type,
                  },
                  callback: function (data) {
                    if (data) {
                      if (data.message)
                        if (data.message.unit) {
                          cur_frm.set_value("unit", data.message.unit);
                        }
                    }
                  },
                });
                }
                
              }
            },
          });
          }
          
        }
      },
    });
 
    }
  
  },
});

frappe.ui.form.on("Fuel Log Entry", "on_submit", function (frm, cdt, cdn) {
  //    alert("On submit");
});

