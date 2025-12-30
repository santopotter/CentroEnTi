$(document).ready(function () {
  // Se llena combo de ambientes
  getComboAmbiente("dvAmbiente", "selectAmbiente");
  // Se llena input de Rut
  getRut("inputRut", "dvRut");

  //==============================// INICIA EL MANUAL ================================
  $("#manual").hide();
  let nom_manual = "Agregar Usuarios a Empresa"; // ACA SE DEBE COLOCAR EL NOMBRE DEL CAMPO LA TABLA QUE SE APUNTA A LOS TITULOS DEL PORTAL.
  if (nom_manual == "") {
    $("#manual").hide();
  }
  else {
    $.ajax({
      type: "POST",
      dataType: "json",
      url: host + "/manual_usuario",
      data: JSON.stringify({
        nom_manual: nom_manual,
      }),
      contentType: "application/json; charset=UTF-8",
      cache: false,
      processData: false,
      beforeSend: function () {

      },
      success: function (data) {
        let datos = data.data;
        let link = datos[0].length
        if (link > 3) {
          $("#manual").show();
          $('#manual').attr("href", datos[0]);
        }

        $("#cargando").hide();

      },
      error: function (jqXhr, textStatus, errorThrown) {
        if (jqXhr.status == 401) {
          error_unauthorized();
        } else {
          cargarDatosModal(
            "danger",
            "Su solicitud NO se ha realizado. Contacte a equipo TDM",
            "lg"
          );
        }
        $("#cargando").hide();
        limpiarCampos();
      }

    }, 800000); // Tiempo de espera para procesar el Ajax

  }
  //==============================// TERMINA EL MANUAL ================================

  $("#form_ag_emp").on("submit", function (e) {
    e.preventDefault();
    var formData = new FormData(document.querySelector("form"));
    var rut_completo = formData.get('inputRut');
    var rutSinFormat = separarsRut(rut_completo)
    var ambiente = formData.get('selectAmbiente');
    var tipoUsuario = formData.get('cboTipoUsuario');
    var nroUsuarios = formData.get('txtNroUsuarios');
    var convenio = formData.get('idconvenio');
    var tipo_rut_usuario = formData.get('cboTipoRutUsuario');
    var tipo_dv = formData.get('cboTipoDV');

    var usuario = usernt;
    var rut = rutSinFormat[0];
    var dv = rutSinFormat[1];

    var data = {
      rut_empresa: rut,
      dv_empresa: dv,
      ambiente: ambiente,
      tipo_usuario: tipoUsuario,
      nro_usuarios: nroUsuarios,
      convenio: convenio,
      tipo_rut_usuario: tipo_rut_usuario,
      tipo_dv: tipo_dv,
      usuario: usernt
    }

    var url = host + "/agregar_usuarios_empresa";
    jsonData = JSON.stringify(data);
    console.log(formData);
    $.ajax({
      type: "POST",
      headers: { "Authorization": "Bearer " + token },
      dataType: "json",
      url: url,
      data: jsonData,
      contentType: "application/json; charset=UTF-8",
      cache: false,
      processData: false,
      beforeSend: function () {
        $("#loading").show();
      },
      success: function (data) {
        $("#loading").hide();
        console.log("data.data[0]" + data.data[0])
        if (data.data[0] != "ERROR") {
          cargarDatosModal("success", "Agregar usuario Empresa", "lg", data.data);
          $("#form_ag_emp")[0].reset();
        }
        else {
          cargarDatosModal("danger", "Ocurrio un error inesperado por favor vuelva a intentar y si el error persiste contacte a equipoTDM");
        }

      },
      error: function (jqXhr, textStatus, errorThrown) {
        $("#loading").hide();
        if (jqXhr.status == 401) {
          error_unauthorized();
        } else {
          cargarDatosModal(
            "danger",
            "Su solicitud NO se ha realizado. Contacte a equipo TDM",
            "lg"
          );
        }
      },
      timeout: 360000
    });
  });

  /* va a buscar las cuentas corrientes asociadas al convenios y empresa por ambiente*/
  $("#selectAmbiente").on("change", function () {
    var formData = new FormData(document.querySelector("form"));
    $('#idconvenio').removeAttr('disabled');
    var ambiente = $("#selectAmbiente").val()
    var rutempresa = $("#inputRut").val()
    var rutSinFormat = separarsRut(rutempresa)
    var txtConvenio = $('#idconvenio').val().trim()
    $.ajax({
      type: "POST",
      dataType: "json",
      url: host + "/general_empresas/buscar_convenios_empresa",
      data: JSON.stringify({
        ambiente: ambiente
        , rutempresa: rutSinFormat[0]
        , convenio: txtConvenio
      }),
      contentType: "application/json; charset=UTF-8",
      cache: false,
      processData: false,
      beforeSend: function () {
        $("#loading").show();
      },
      success: function (data) {
        $("#loading").hide();

        var datos = [];
        var contador = 0
        $.each(data.data, function (key, base) {
          datos.push({ value: base[0], text: base[0] });
        });
        if (datos.length < 1) {
          $.notify({
            icon: 'fa fa-times-circle',
            message: "No se encontraron convenios configurados para la empresa y ambiente ingresados."
          }, {
            type: 'danger'
          });
          $('#idconvenio').attr('disabled', true)
          $('#idconvenio').val("")
        } else {
          $('#idconvenio').remove();
          getSelect("idconvenio", datos, "selconvenio", "select-search");

        }
      },
      error: function (jqXhr, textStatus, errorThrown) {
        $("#loading").hide();
        $.notify({
          icon: 'fa fa-times-circle',
          message: "Su solicitud no ha sido realizada!!"
        }, {
          type: 'danger'
        });
      },
      timeout: 100000
    });
  });

  $('#selconvenio').on("change", function () {
    var formData = new FormData(document.querySelector("form"));
    var convenio = $('#idconvenio').val();
    var ambiente = formData.get('selectAmbiente');
    var rutempresa = $("#inputRut").val()
    var rutSinFormat = separarsRut(rutempresa)

    $.ajax({
      type: "POST",
      dataType: "json",
      url: host + "/general_empresas/buscar_tipo_empresa",
      data: JSON.stringify({
        ambiente: ambiente
        , rutempresa: rutSinFormat[0]
        , convenio: convenio
      }),
      contentType: "application/json; charset=UTF-8",
      cache: false,
      processData: false,
      beforeSend: function () {
        $("#loading").show();
      },
      success: function (data) {
        $("#loading").hide();
        var valor = data.data;
        if (valor == "") {
          $.notify({
            icon: 'fa fa-times-circle',
            message: "No se encontró el tipo de empresa para el convenios de la empresa y ambiente ingresados."
          }, {
            type: 'danger'
          });
        } else {
          $('#txtTipoEmpresa').val(valor)
        }
      },
      error: function (jqXhr, textStatus, errorThrown) {
        $("#loading").hide();
        $.notify({
          icon: 'fa fa-times-circle',
          message: "Su solicitud no ha sido realizada!!"
        }, {
          type: 'danger'
        });
      },
      timeout: 100000
    });
  });


  $("#inputRut").on("focusin", function () {
    $('#idconvenio').remove();
    getSelect("idconvenio", [], "selconvenio", "select-search");
    $("#idconvenio").attr('disabled', 'disabled');
    $('#txtTipoEmpresa').val("");
    $('#selectAmbiente').val("");
  });

  $("#inputRut").on("change", function () {
    var txtRut = document.getElementById('inputRut');
    var esValido = checkRut(txtRut);
    if (esValido == false) {
      if (txtRut.value != "") {
        $('#inputRut').val("");
        $('#inputRut').focus();
        cargarDatosModal("danger", "Debe ingresar un rut valido");
      }
    }
  });

  $("#inputRut").on("focusout", function () {
    var txtRut = document.getElementById('inputRut');
    var esValido = checkRut(txtRut);
    if (esValido == false) {
      $('#inputRut').val("");
      $('#inputRut').focus();
    }
  });
});

