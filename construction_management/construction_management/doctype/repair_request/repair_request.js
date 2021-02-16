// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Repair Request", {
  refresh: function (frm) {},
});

var alculate_total_cost = function (doc) {
  var measurements = doc.table_9 || [];
  console.log(measurements);
  doc.cost_total_13 = 0.0;
  for (var i = 0; i < measurements.length; i++) {
    cost_total_13 = measurements[i].cost;
    doc.cost_total_13 += cost_total_13;
    console.log("hello");
  }
  refresh_field("cost_total_13");
};

cur_frm.cscript.validate = function (doc, dt, dn) {
  calculate_total_cost(doc);
};

frappe.ui.form.on("Repair Request", {
  refresh: function (frm) {
    frm.add_custom_button(
      __("Open"),
      function () {
        document_status = "open";
        cur_frm.set_df_property("field_name", "read_only", 1);
        cur_frm.set_value("document_status", document_status);
        console.log(cur_frm.doc.document_status);
      },
      __("Status")
    );

    frm.add_custom_button(
      __("On Repair"),
      function () {
        document_status = "on repair";
        cur_frm.set_df_property("field_name", "read_only", 1);
        cur_frm.set_value("document_status", document_status);
        console.log(cur_frm.doc.document_status);
      },
      __("Status")
    );

    frm.add_custom_button(
      __("Repaired"),
      function () {
        document_status = "repaired";
        cur_frm.set_df_property("field_name", "read_only", 1);
        cur_frm.set_value("document_status", document_status);
        console.log(cur_frm.doc.document_status);
      },
      __("Status")
    );

    frm.add_custom_button(
      __("Pending"),
      function () {
        document_status = "pending";
        cur_frm.set_df_property("field_name", "read_only", 1);
        cur_frm.set_value("document_status", document_status);
        console.log(cur_frm.doc.document_status);
      },
      __("Status")
    );

    frm.add_custom_button(
      __("Stuck"),
      function () {
        document_status = "stuck";
        cur_frm.set_df_property("field_name", "read_only", 1);
        cur_frm.set_value("document_status", document_status);
        console.log(cur_frm.doc.document_status);
      },
      __("Status")
    );
  },
});
