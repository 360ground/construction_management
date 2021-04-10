// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt


var material_amounts = {}

function deductAmount(item_code){

}


function setFilter(frm){
  if((cur_frm.doc.project||"").length == 0){
    frm.set_query("plate","fuel_log_table", function () {
      return {
        filters: {
          name: ["in",["_"]]
        }
      }
    });
  }

  if((cur_frm.doc.project_warehouse||"").length == 0){
    material_amounts = {}
    frm.set_query("item","materials", function () {
      return {
        filters: {
          name: ["in",["_"]]
        }
      }
    });
  }



  setFilterExclusive(frm)

  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Equipment Movement",
      fields: ["equipment_profile"],
      filters: {
        project: cur_frm.doc.project||"",
      },
    },
    callback: function (data) {
      var profiles = data.message.map(v=>v.equipment_profile)
      frm.set_query("plate","fuel_log_table", function () {
        return {
          filters: {
            name: ["in",["_",...profiles]]
          }
        }
      });
    },
  });

  const mappers = [
    ["activity","materials"],
    ["activity","fuel_log_table"]
  ]
  mappers.map(v=>{
    frm.set_query(v[0], v[1], function () {
      return {
        filters: {
          project:  cur_frm.doc.project||"_"
        }
      }
    });
  })
}

function setFilterExclusive(frm){
  console.log("hi")
  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Bin",
      fields: ["item_code","actual_qty"],
      filters: {
        warehouse: cur_frm.doc.project_warehouse||"",
      },
    },
    callback: function (data) {
      material_amounts = {}
      const items = data.message.map(v => {
        material_amounts[v.item_code] = v.actual_qty
        return v.item_code
      });
      frm.set_query("item","materials", function () {
        return {
          filters: {
            name: ["in",["_",...items]]
          }
        }
      });

    },
  });

}


function setProjectWarehouse(frm){
  if((frm.doc.project_warehouse || "").length < 1){
    if((frm.doc.project || "").length >0){
      frappe.call({
        method: "frappe.client.get_value",
        args: {
          doctype: "Construction Project",
          fieldname: ["warehouse"],
          name:frm.doc.project
        },
        callback:function(data){
          frm.set_value("project_warehouse",data.message.warehouse)
          setFilter(frm);
        }
      })
    }
  }

}

frappe.ui.form.on("Material Log", {
  validate: function (frm) {},
  onload: function (frm){
    setFilter(frm);
    setProjectWarehouse(frm)
  },
  refresh: function (frm){
    setFilter(frm);
    setProjectWarehouse(frm)
  },
  project: function (frm) {
    setFilter(frm)
    setProjectWarehouse(frm)
  },
  project_warehouse: function (frm) {setFilterExclusive(frm)}
});



var eq_to_item = {}


function predicateFuelRequirement(frm, cdt, cdn){
  const d = locals[cdt][cdn];
  const qty = d["qty"];
  const itemname = eq_to_item[d["plate"]];
  if((itemname||"").length >0){
    if((qty||"") != ""){
      if((material_amounts[itemname]||0) < 1){
        frappe.throw(`It seems that you don't have enough ${itemname} in the project's warehouse.`)
      }else{
        if((material_amounts[itemname]||0) < qty){
          d.qty = "";
          frm.refresh_field("fuel_log_table");
          frappe.throw(`It seems that you don't have enough ${itemname} (${material_amounts[itemname]||0}) in the project's warehouse to fill the required ${qty} units.`)
        }
      }
    }
  }

}
frappe.ui.form.on("Fuel Log Entry", "qty", function (frm, cdt, cdn) {
  predicateFuelRequirement(frm,cdt,cdn)
})

frappe.ui.form.on("Fuel Log Entry", "plate", function (frm, cdt, cdn) {
  var d = locals[cdt][cdn];
  var plate = d["plate"];

  var fueltype;
  var itemname;
  var unitprice;
  var latestoddo = 0;
  if ((plate || "").length < 1) return
  frappe.call({
    method: "frappe.client.get",
    args: {
      doctype: "Equipment Profile",
      name: plate,
    },
    callback: function (data) {
      fueltype = data.message.fuel_type;
      if ((fueltype || "").length < 1) return
      frappe.call({
        method: "frappe.client.get",
        args: {
          doctype: "Fuel",
          filters: { fuel_type: fueltype },
        },
        callback: function (data2) {
          frappe.model.set_value(
              d.doctype,
              d.name,
              "fuel_item",
              data2.message.item
          );
          itemname = data2.message.item;
          if ((itemname || "").length < 1) return
          eq_to_item[plate] = itemname;
          if((material_amounts[itemname]||0) < 1){
            frappe.throw(`It seems that you don't have enough ${fueltype} in the project's warehouse.`)
            return
          }else{
            predicateFuelRequirement(frm,cdt,cdn)
          }
          frappe.call({
            method: "frappe.client.get_value",
            args: {
              doctype: "Item Price",
              filters: { item_code: itemname },
              fieldname: ["price_list_rate"]
            },
            callback: function (data3) {
              if (data3.message.price_list_rate) {
                unitprice = data3.message.price_list_rate;
              frappe.model.set_value(
                d.doctype,
                d.name,
                "unit_price",
                unitprice
              );
              } else {
                frappe.new_doc("Item Price", {
                  item_code: itemname
                }, doc => {
                  doc.item_code = itemname
                });
                frappe.show_alert({
                  message: __("The Item you select doesn't have Item Price, Create one for it in the dialog"),
                  indicator: 'orange'
                }, 10);
              }
            },
          });
        },
      });
    },
  });


});

frappe.ui.form.on("Material Log Entry", "activity", function (frm, cdt, cdn) {
  var doc = locals[cdt][cdn];
  var doc = locals[cdt][cdn];
  var activity = doc["activity"];
  console.log("act: ", activity);
  frappe.call({
    method: "frappe.client.get_value",
    args: {
      doctype: "Activity Planning",
      fieldname: ["activity_description"],
      filters: {
        name: activity,
      },
    },
    callback: function (data) {
      if (data) {
        data = data.message;
        if (data) {
          frappe.model.set_value(
            doc.doctype,
            doc.name,
            "activity_description",
            data.activity_description
          );
        }
      }
    },
  });
});

function predicateMaterialRequirement(frm, cdt, cdn){
  const d = locals[cdt][cdn];
  const qty = d["qty"];
  const itemname = d.item;
  if((itemname||"").length >0){
    if((qty||"") != ""){
      if((material_amounts[itemname]||0) < 1){
        frappe.throw(`It seems that you don't have enough ${itemname} in the project's warehouse.`)
      }else{
        if((material_amounts[itemname]||0) < qty){
          d.qty = "";
          frm.refresh_field("fuel_log_table");
          frappe.throw(`It seems that you don't have enough ${itemname} (${material_amounts[itemname]||0}) in the project's warehouse to fill the required ${itemname}.`)
        }
      }
    }
  }

}

frappe.ui.form.on("Material Log Entry","qty",function (frm, cdt, cdn) {
  predicateMaterialRequirement(frm, cdt, cdn)
})

frappe.ui.form.on("Material Log Entry", "item", function (frm, cdt, cdn) {
  var doc = locals[cdt][cdn];
  var item = doc["item"];
  var unitprice;
  if((item||"").length >0){
    if((material_amounts[item]||0) < 1){
      frappe.throw(`It seems that you don't have enough ${item} in the project's warehouse.`)
      return
    }else {
      predicateMaterialRequirement(frm, cdt, cdn)
    }
  }
  frappe.call({
    method: "frappe.client.get_value",
    args: {
      doctype: "Item Price",
      filters: { item_code: item },
      fieldname: ["price_list_rate"],
    },
    callback: function (data) {
      data = data.message;
      if (data.price_list_rate) {
        unitprice = data.price_list_rate;
        frappe.model.set_value(doc.doctype, doc.name, "unit_price", unitprice);
      } else {
        frappe.new_doc("Item Price", {
          item_code: item
        }, doc => {
          doc.item_code = item
        });
        frappe.show_alert({
          message:__("The Item you select doesn't have Item Price, Create one for it in the dialog"),
          indicator:'orange'
        }, 10);
      }
    },
  });

  frappe.call({
    method: "frappe.client.get_value",
    args: {
      doctype: "Item",
      fieldname: ["stock_uom"],
      filters: {
        name: item,
      },
    },
    callback: function (data) {
      if (data) {
        data = data.message;
        if (data.stock_uom) {
          frappe.model.set_value(doc.doctype, doc.name, "unit", data.stock_uom);
        }
      }
    },
  });
});

frappe.ui.form.on("Material Log", "onload", function (frm) {
  frm.set_value("date", frappe.datetime.add_days(frappe.datetime.nowdate(), 0));
});



frappe.ui.form.on(
  "Fuel Log Entry",
  "odometer_reading_engine_hour",
  function (frm, cdt, cdn) {
    console.log("Wishing it would work")
    var d = locals[cdt][cdn];
    var plate = d["plate"];
    var curoddo = d["odometer_reading_engine_hour"];
    var fueltype;
    var itemname;
    var unitprice;
    var latestoddo = 0;
    var lastfuel = 0;
    
    
    if ((curoddo || -1) != -1) {
      frappe.call({
        method: "frappe.client.get_list",
        args: {
          doctype: "Fuel Log Entry",
          fields: ["odometer_reading_engine_hour", "qty"],
          filters: {
            plate: plate,
          },
          parent: "Material Log"
        },
        callback: function (data) {
          
          for (var i = 0; i < data.message.length; i++) {
            if (
              latestoddo - 1 <
              data.message[i].odometer_reading_engine_hour - 1
            ) {
              latestoddo = data.message[i].odometer_reading_engine_hour;
              lastfuel = data.message[i].qty;
            }
          }
          if (latestoddo == 0) {
            frappe.call({
              method: "frappe.client.get_value",
              args: {
                doctype: "Equipment Profile",
                fieldname: ["speedo_meter_reading"],
                filters: {
                  name: plate,
                },
              },
              callback: function (data) {
                latestoddo = data.message.speedo_meter_reading || 0;
                lastfuel = 0;
                frappe.model.set_value(
                  d.doctype,
                  d.name,
                  "previous_reading",
                  latestoddo
                );
                frappe.model.set_value(
                  d.doctype,
                  d.name,
                  "previous_fuel",
                  lastfuel
                );
                if (curoddo - 1 < latestoddo - 1) {
                  msgprint(
                    "<i>Current Engine Hour \\ Odometer reading less than Previous Value\n<i> -\n" +
                    latestoddo +
                    "<i>- Please enter a valid data<i>",
                    "Error"
                  );
                  frappe.model.set_value(
                    d.doctype,
                    d.name,
                    "odometer_reading_engine_hour",
                    ""
                  );
                }
              }
            });
          } else {
            frappe.model.set_value(
              d.doctype,
              d.name,
              "previous_reading",
              latestoddo
            );
            frappe.model.set_value(
              d.doctype,
              d.name,
              "previous_fuel",
              lastfuel
            );
            if (curoddo - 1 < latestoddo - 1) {
              msgprint(
                "<i>Current Engine Hour \\ Odometer reading less than Previous Value\n<i> -\n" +
                latestoddo +
                "<i>- Please enter a valid data<i>",
                "Error"
              );
              frappe.model.set_value(
                d.doctype,
                d.name,
                "odometer_reading_engine_hour",
                ""
              );
            }
          }

        },
      });
    }
  }
);

/*
frappe.model.set_value(d.doctype, d.name, "qty", data.message.fuel);
*/
