$(document).ready(function () {
  recuperar_establecimiento();

  // Cuando se selecciona un establecimiento, cargar cursos y estudiantes
  $("#form_filtro_registro").on("submit", function (e) {
    e.preventDefault();
    const idestablecimiento = $("#idestablecimiento").val();
    if (!idestablecimiento) return alert("Seleccione un establecimiento.");

    $("#id_establecimiento_hidden").val(idestablecimiento);
    cargar_cursos(idestablecimiento);
    cargar_estudiantes();
    $("#modalAgregarRegistro").modal("show");
  });

  // Al seleccionar un estudiante, obtener el rut sin dígito verificador
  $("#id_estudiante").on("change", function () {
    const selectedOption = $(this).find("option:selected").text();
    const rutCompleto = selectedOption.match(/\((\d+)\)/); // busca el rut dentro de paréntesis
    if (rutCompleto) {
      $("#rut").val(rutCompleto[1]); // guarda solo los números
    } else {
      $("#rut").val("");
    }
  });

  // Enviar nuevo registro
  $("#form_agregar_registro").on("submit", function (e) {
    e.preventDefault();

    const datos = {
      id_estudiante: $("#id_estudiante").val(),
      rut: $("#rut").val(),
      id_establecimiento: $("#id_establecimiento_hidden").val(),
      id_curso: $("#id_curso").val(),
      gestion: $("input[name='gestion']").val(),
      fecautorizacion: $("input[name='fecautorizacion']").val()
    };

    $.ajax({
      type: "POST",
      url: "/registro/agregar",
      data: JSON.stringify(datos),
      contentType: "application/json; charset=utf-8",
      success: function () {
        alert("✅ Registro agregado correctamente.");
        $("#modalAgregarRegistro").modal("hide");
        $("#form_agregar_registro")[0].reset();
      },
      error: function () {
        alert("❌ Error al guardar el registro.");
      }
    });
  });
  // ✅ Al cerrar el modal, limpiar formulario
$('#modalAgregarRegistro').on('hidden.bs.modal', function () {
  $('#form_agregar_registro')[0].reset();
  $('#id_estudiante').val('').trigger('change');
  $('#id_curso').val('').trigger('change');
});

});

function recuperar_establecimiento() {
  $.get("/recuperar_establecimientos", function (data) {
    let select = $("#idestablecimiento");
    select.empty().append('<option value="">Seleccione</option>');
    data.forEach(est => {
      select.append(`<option value="${est.id_establecimiento}">${est.nombre}</option>`);
    });
  });
}

function cargar_cursos(idestablecimiento) {
  $.ajax({
    type: "POST",
    url: "/recuperar_cursos",
    data: JSON.stringify({ idestablecimiento }),
    contentType: "application/json; charset=UTF-8",
    dataType: "json",
    success: function (data) {
      let select = $("#id_curso");
      select.empty().append('<option value="">Seleccione</option>');
      data.forEach(curso => {
        select.append(`<option value="${curso.id_curso}">${curso.sigla}</option>`);
      });
    },
    error: function () {
      alert("❌ Error al cargar cursos.");
    }
  });
}

function cargar_estudiantes() {
  $.get("/recuperar_estudiantes", function (data) {
    let select = $("#id_estudiante");
    select.empty().append('<option value="">Seleccione</option>');
    data.forEach(est => {
      select.append(`<option value="${est.id_estudiante}">${est.nombre_completo} (${est.rut})</option>`);
    });
  });
}

