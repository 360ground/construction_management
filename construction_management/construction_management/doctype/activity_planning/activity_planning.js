// Copyright (c) 2017, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Activity Planning", {
  refresh: function (frm) {
    console.log("Load the things here ");
    table_fetch_activities(frm);
    fetch_contract_value(frm);
  },
});

frappe.ui.form.on("Activity Planning", {
  working_days: function (frm) {
    var working_days = frm.doc.working_days;
    var contract_quantity = frm.doc.contract_quantity;

    if (
      typeof working_days !== "undefined" &&
      typeof contract_quantity !== "undefined"
    ) {
      var daily_load = Number(contract_quantity) / Number(working_days);
      frm.set_value("daily_load", daily_load);
      refresh_field("daily_load");
    }
  },
  activity: function (frm) {
    console.log("Value Changed for Activity Field LOL YaY");
    console.log(frm.doc.activity);
    frappe.call({
      method: "frappe.client.get_list",
      args: {
        doctype: "Activity Item",
        fields: ["unit", "unit_rate"],
        filters: {
          name: frm.doc.activity,
        },
      },
      callback: function (data) {
        if (data) {
          data = data.message[0];
          if (data) {
            frm.set_value("unit", data.unit);
            frm.set_value("unit_rate", data.unit_rate);
          }
        }
      },
    });
  },
});

frappe.ui.form.on("Activity Planning", {
  contract_quantity: function (frm) {
    var working_days = frm.doc.working_days;
    var contract_quantity = frm.doc.contract_quantity;
    var unit_rate = frm.doc.unit_rate;

    if (
      typeof working_days !== "undefined" &&
      typeof contract_quantity !== "undefined"
    ) {
      var daily_load = Number(contract_quantity) / Number(working_days);
      frm.set_value("daily_load", daily_load);
      refresh_field("daily_load");
    }

    if (
      typeof unit_rate !== "undefined" &&
      typeof contract_quantity !== "undefined"
    ) {
      var contract_amount = Number(contract_quantity) * Number(unit_rate);
      frm.set_value("contract_amount", contract_amount);
      refresh_field("contract_amount");
    }
  },
});

frappe.ui.form.on(
  "Equipment Activity Planning",
  "equipment_type",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var contract = d["equipment_type"];

    frappe.call({
      method: "frappe.client.get_list",
      args: {
        doctype: "Equipment Contract Table",
        fields: ["equipment_profile"],
        filters: {
          name: contract,
        },
      },
      callback: function (data) {
        //console.log(data.message[0].equipment_profile)
        frappe.model.set_value(
          d.doctype,
          d.name,
          "equipment_type",
          data.message[0].equipment_profile
        );
      },
    });
  }
);

frappe.ui.form.on("Activity Planning", {
  unit_rate: function (frm) {
    console.log("we are here.....");
    var unit_rate = frm.doc.unit_rate;
    var contract_quantity = frm.doc.contract_quantity;

    if (
      typeof unit_rate !== "undefined" &&
      typeof contract_quantity !== "undefined"
    ) {
      var contract_amount = Number(contract_quantity) * Number(unit_rate);
      frm.set_value("contract_amount", contract_amount);
      refresh_field("contract_amount");
    }
  },
});

var total_act = 0;

function table_fetch_activities(frm) {
  console.log("lets fetch some sheet");
  frappe.call({
    method: "frappe.client.get_list",
    args: {
      parent: "Daily Entry",
      doctype: "Activity Entry",
      fields: ["activity", "amout"],
      filters: {
        activity: cur_frm.doc.name,
      },
      limit_page_length: 5,
    },
    callback: function (res) {
      console.log("oh come on this is sheet...");
      console.log(res);
      total_act = 0;
      $.each(res.message, function (i, d) {
        total_act += res.message[i].amout;
      });
      var ta = total_act;
      var activity_progress = 0;
      activity_progress =
        (total_act / cur_frm.doc.contract_quantity == 0
          ? 1
          : cur_frm.doc.contract_quantity) * 100;
      total_act = total_act * cur_frm.doc.working_unit_rate;

      console.log("---------------------------");
      console.log("total_act: ", total_act);
      console.log("contract_quality: ", cur_frm.doc.contract_quantity);
      console.log("working unit rate", cur_frm.doc.working_unit_rate);
      console.log("activity progress", activity_progress);
      console.log("---------------------------");

      frm.set_value("actual_price", total_act);
      refresh_field("actual_price");

      frm.set_value("activity_progress", activity_progress);
      refresh_field("activity_progress");

      var estimated_income = 0;
      var actual_income = 0;
      var income_variance = 0;
      var rate_variation = 0;

      rate_variation = cur_frm.doc.unit_rate - cur_frm.doc.working_unit_rate;
      estimated_income = rate_variation * cur_frm.doc.contract_quantity;

      actual_income = rate_variation * ta;
      income_variance = estimated_income - actual_income;
      if (income_variance < 0) {
        console.log("The project is at risk");
        actual_income = 0;
      }
      var variance = 0;
      var contract_amount =
        cur_frm.doc.contract_quantity * cur_frm.doc.unit_rate;
      variance = contract_amount - cur_frm.doc.actual_price;

      frm.set_value("estimated_income", estimated_income);
      refresh_field("estimated_income");
      frm.set_value("actual_income", actual_income);
      refresh_field("actual_income");
      frm.set_value("income_variance", income_variance);
      refresh_field("income_variance");
      frm.set_value("variance", variance);
      refresh_field("variance");
    },
  });
}
// actual_price  variance  contract_amount
frappe.ui.form.on("Activity Planning", {
  actual_price: function (frm) {
    var contract_amount = frm.doc.contract_amount;
    var actual_price = frm.doc.actual_price;
    // if((typeof unit_rate !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
    // var variance = Number(contract_amount) - Number(actual_price)
    // frm.set_value('variance', variance);
    // refresh_field('variance');

    if (cur_frm.doc.variance < 0) {
      cur_frm.doc.variance;
      //to do change color to Red
      console.log("project is taking a lot of resource");
    }
  },
});

frappe.ui.form.on(
  "Equipment Activity Planning",
  "hour",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var hour = d["hour"];
    var working_days = frm.doc.working_days;
    var daily_work_hour = frm.doc.daily_work_hour;
    var daily_equipment_hour = hour / working_days;

    frappe.model.set_value(
      d.doctype,
      d.name,
      "daily_load",
      daily_equipment_hour
    );
  }
);

function fetch_contract_value(frm) {
  //get all equipment movement
  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Construction Project",
      fields: "contract_amount",
      filters: {
        name: cur_frm.doc.project,
      },
      fieldname: [],
    },
    callback: function (data) {
      console.log("contract_amount: ", cur_frm.doc.contract_amount);
      console.log("data: ", data);
      var weight =
        (cur_frm.doc.contract_amount / data.message[0].contract_amount) * 100;
      console.log("Set Activity Weight: ", weight);
      frm.set_value("activity_weight", weight);
      refresh_field("activity_weight");
    },
  });
}
