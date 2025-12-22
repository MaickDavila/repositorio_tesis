/**
 * Funcionalidades del formulario de tesis
 * Maneja Select2, extracción de PDFs, preview de archivos, formset de resúmenes, etc.
 */

document.addEventListener("DOMContentLoaded", function () {
  initSelect2();
  initCreateEntityButtons();
  initPDFExtraction();
  initFilePreviews();
  initResumenFormset();
  initFormValidation();
  initCreateEntityModals();
  initUploadAllPDFs();
});

/**
 * Inicializa Select2 para todos los campos select
 */
function initSelect2() {
  $(".select2").select2({
    theme: "bootstrap-5",
    width: "100%",
    language: {
      noResults: function () {
        return "No se encontraron resultados";
      },
      searching: function () {
        return "Buscando...";
      },
    },
  });
}

/**
 * Función eliminada: initFacultadEscuelaDependency
 * El campo escuela ha sido removido del formulario
 */

/**
 * Inicializa los botones para crear nuevas entidades (autores, asesores, jurados)
 */
function initCreateEntityButtons() {
  $("#btn-new-autor").on("click", function () {
    window.open(
      "/autores/nuevo/",
      "nuevoAutor",
      "width=800,height=600,scrollbars=yes,resizable=yes"
    );
  });

  $("#btn-new-asesor").on("click", function () {
    window.open(
      "/asesores/nuevo/",
      "nuevoAsesor",
      "width=800,height=600,scrollbars=yes,resizable=yes"
    );
  });

  $("#btn-new-jurado").on("click", function () {
    window.open(
      "/jurados/nuevo/",
      "nuevoJurado",
      "width=800,height=600,scrollbars=yes,resizable=yes"
    );
  });

  $("#btn-new-palabra-clave").on("click", function () {
    window.open(
      "/palabras-clave/nuevo/?popup=1",
      "nuevaPalabraClave",
      "width=800,height=600,scrollbars=yes,resizable=yes"
    );
  });

  window.addEventListener("message", function (event) {
    if (event.data && event.data.type === "entity_created") {
      const entityType = event.data.entityType;
      const entityId = event.data.entityId;
      const entityName = event.data.entityName;

      let selectId = "";
      if (entityType === "autor") {
        selectId = "#id_autores";
      } else if (entityType === "asesor") {
        selectId = "#id_asesores";
      } else if (entityType === "jurado") {
        selectId = "#id_jurados";
      } else if (entityType === "palabra_clave") {
        selectId = "#id_palabras_clave";
      }

      if (selectId) {
        const select = $(selectId);
        const option = new Option(entityName, entityId, true, true);
        select.append(option).trigger("change");
      }
    }
  });
}

/**
 * Inicializa la funcionalidad de extracción de datos de PDFs
 */
function initPDFExtraction() {
  const btnExtract = $("#btn-extract-data");
  const modal = $("#extractedDataModal");
  const form = $("#tesis-form");

  if (!btnExtract.length) return;

  btnExtract.on("click", function () {
    const tesisPdf = document.getElementById("id_tesis_pdf").files[0];
    const autorizacionPdf = document.getElementById(
      "id_formulario_autorizacion_pdf"
    ).files[0];

    if (!tesisPdf && !autorizacionPdf) {
      if (typeof Swal !== "undefined") {
        Swal.fire({
          icon: "warning",
          title: "Archivos requeridos",
          text: "Por favor, seleccione al menos un archivo PDF (tesis o autorización) para extraer datos.",
          confirmButtonText: "Entendido",
        });
      } else {
        alert(
          "Por favor, seleccione al menos un archivo PDF para extraer datos."
        );
      }
      return;
    }

    const formData = new FormData();
    if (tesisPdf) {
      formData.append("tesis_pdf", tesisPdf);
    }
    if (autorizacionPdf) {
      formData.append("autorizacion_pdf", autorizacionPdf);
    }

    btnExtract.prop("disabled", true);
    btnExtract.html(
      '<i class="fas fa-spinner fa-spin me-2"></i>Extrayendo datos...'
    );

    const csrftoken = document.querySelector(
      "[name=csrfmiddlewaretoken]"
    ).value;

    fetch("/api/extract-pdf/", {
      method: "POST",
      headers: {
        "X-CSRFToken": csrftoken,
      },
      body: formData,
    })
      .then((response) => response.json())
      .then((data) => {
        btnExtract.prop("disabled", false);
        btnExtract.html(
          '<i class="fas fa-magic me-2"></i>Extraer Datos de PDFs'
        );

        if (data.status === "success" && data.data) {
          fillFormWithExtractedData(data.data);

          showExtractedDataModal(data.data);
        } else {
          const message =
            data.message || "No se pudieron extraer datos de los archivos PDF.";
          if (typeof Swal !== "undefined") {
            Swal.fire({
              icon: "info",
              title: "Extracción completada",
              text: message,
              confirmButtonText: "Entendido",
            });
          } else {
            alert(message);
          }
        }
      })
      .catch((error) => {
        console.error("Error al extraer datos:", error);
        btnExtract.prop("disabled", false);
        btnExtract.html(
          '<i class="fas fa-magic me-2"></i>Extraer Datos de PDFs'
        );

        if (typeof Swal !== "undefined") {
          Swal.fire({
            icon: "error",
            title: "Error",
            text: "Ocurrió un error al procesar los archivos PDF. Por favor, intente nuevamente.",
            confirmButtonText: "Entendido",
          });
        } else {
          alert("Error al procesar los archivos PDF.");
        }
      });
  });
}

/**
 * Llena el formulario con los datos extraídos del PDF
 */
function fillFormWithExtractedData(data) {
  if (
    data.title &&
    typeof data.title === "string" &&
    $("#id_titulo").val() === ""
  ) {
    $("#id_titulo").val(data.title);
  }

  if (data.year && $("#id_anio_emision").val() === "") {
    const yearValue = String(data.year).trim();
    if (yearValue && /^\d{4}$/.test(yearValue)) {
      $("#id_anio_emision").val(yearValue);
    }
  }

  if (data.faculty && $("#id_facultad").val() === "") {
    if (data.faculty.id) {
      $("#id_facultad").val(data.faculty.id).trigger("change");
    } else if (data.faculty.name) {
      const facultadOption = $("#id_facultad option")
        .filter(function () {
          const optionText = $(this).text().toLowerCase();
          const facultyText = String(data.faculty.name).toLowerCase();
          return optionText.includes(facultyText);
        })
        .first();
      if (facultadOption.length) {
        $("#id_facultad").val(facultadOption.val()).trigger("change");
      }
    }
  }

  if (data.work_type && $("#id_tipo").val() === "") {
    if (data.work_type.id) {
      $("#id_tipo").val(data.work_type.id).trigger("change");
    } else if (data.work_type.name) {
      const tipoOption = $("#id_tipo option")
        .filter(function () {
          const optionText = $(this).text().toLowerCase();
          const workTypeText = String(data.work_type.name).toLowerCase();
          return optionText.includes(workTypeText);
        })
        .first();
      if (tipoOption.length) {
        $("#id_tipo").val(tipoOption.val()).trigger("change");
      }
    }
  }

  if (data.authors && Array.isArray(data.authors) && data.authors.length > 0) {
    const autorIds = data.authors
      .filter((author) => author && author.id)
      .map((author) => String(author.id));

    if (autorIds.length > 0) {
      const autorSelect = $("#id_autores");
      autorSelect.val(autorIds).trigger("change");
    }
  }

  if (
    data.advisors &&
    Array.isArray(data.advisors) &&
    data.advisors.length > 0
  ) {
    const asesorIds = data.advisors
      .filter((advisor) => advisor && advisor.id)
      .map((advisor) => String(advisor.id));

    if (asesorIds.length > 0) {
      const asesorSelect = $("#id_asesores");
      asesorSelect.val(asesorIds).trigger("change");
    }
  }

  if (data.jury && Array.isArray(data.jury) && data.jury.length > 0) {
    const juradoIds = data.jury
      .filter((jury) => jury && jury.id)
      .map((jury) => String(jury.id));

    if (juradoIds.length > 0) {
      const juradoSelect = $("#id_jurados");
      juradoSelect.val(juradoIds).trigger("change");
    }
  }

  if (
    data.abstracts &&
    Array.isArray(data.abstracts) &&
    data.abstracts.length > 0
  ) {
    function isFormEmpty(form) {
      const contenidoTextarea = form.find('textarea[name$="-contenido"]');
      const idiomaSelect = form.find('select[name$="-idioma"]');
      const contenido = (contenidoTextarea.val() || "").trim();
      const idioma = idiomaSelect.val() || "";
      return !contenido && !idioma;
    }

    function fillResumenForm(form, language, content) {
      if (!form || !form.length) return false;

      const contenidoTextarea = form.find('textarea[name$="-contenido"]');

      if (!contenidoTextarea.length) return false;

      contenidoTextarea.val(content.trim());
      contenidoTextarea.trigger("input");

      return true;
    }

    let isCreatingForm = false;
    let creationTimeout = null;

    function createAndFillResumen(language, content, callback) {
      const addButton = $("#add-resumen");
      if (!addButton.length || isCreatingForm) {
        if (callback) callback(false);
        return;
      }

      if (creationTimeout) {
        clearTimeout(creationTimeout);
      }

      isCreatingForm = true;

      const currentCount = $(".resumen-form").length;

      addButton.prop("disabled", true);

      addButton.trigger("click");

      let attempts = 0;
      const maxAttempts = 30;

      const checkInterval = setInterval(() => {
        attempts++;
        const newForms = $(".resumen-form");

        if (newForms.length > currentCount) {
          clearInterval(checkInterval);
          isCreatingForm = false;
          addButton.prop("disabled", false);

          const newForm = newForms.last();
          if (newForm.length) {
            const newIdiomaSelect = newForm.find('select[name$="-idioma"]');

            if (
              newIdiomaSelect.length &&
              newIdiomaSelect.hasClass("select2-hidden-accessible")
            ) {
              try {
                newIdiomaSelect.select2("destroy");
              } catch (e) {}
            }

            if (newIdiomaSelect.length) {
              newIdiomaSelect.select2({
                theme: "bootstrap-5",
                width: "100%",
              });
            }

            creationTimeout = setTimeout(() => {
              fillResumenForm(newForm, null, content);
              if (callback) callback(true);
            }, 200);
          } else if (callback) {
            callback(false);
          }
        } else if (attempts >= maxAttempts) {
          clearInterval(checkInterval);
          isCreatingForm = false;
          addButton.prop("disabled", false);
          if (callback) callback(false);
        }
      }, 50);
    }

    let resumenForms = $(".resumen-form");
    const usedFormIndices = new Set();

    let processIndex = 0;

    function processNextResumen() {
      if (processIndex >= data.abstracts.length) {
        return;
      }

      const abstractText = data.abstracts[processIndex];
      processIndex++;

      if (!abstractText || typeof abstractText !== "string") {
        processNextResumen();
        return;
      }

      resumenForms = $(".resumen-form");
      let formToFill = null;
      let formIndexToUse = -1;

      resumenForms.each(function (index) {
        if (usedFormIndices.has(index)) {
          return true;
        }

        if (isFormEmpty($(this))) {
          formToFill = $(this);
          formIndexToUse = index;
          return false;
        }
      });

      if (formToFill) {
        usedFormIndices.add(formIndexToUse);
        fillResumenForm(formToFill, null, abstractText);
        processNextResumen();
      } else {
        createAndFillResumen(null, abstractText, (success) => {
          if (success) {
            const newForms = $(".resumen-form");
            usedFormIndices.add(newForms.length - 1);
          }
          processNextResumen();
        });
      }
    }

    processNextResumen();
  }
}

/**
 * Muestra un modal con los datos extraídos
 */
function showExtractedDataModal(data) {
  const modal = $("#extractedDataModal");
  const modalContent = modal.find(".modal-content");

  let html = `
        <div class="modal-header">
            <h5 class="modal-title" id="extractedDataModalLabel">
                <i class="fas fa-check-circle text-success me-2"></i>Datos Extraídos
            </h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
            <div class="alert alert-info">
                <i class="fas fa-info-circle me-2"></i>
                Los siguientes datos han sido extraídos y llenados automáticamente en el formulario.
                Revise y ajuste según sea necesario.
            </div>
            <div class="row">
    `;

  if (data.title && typeof data.title === "string") {
    html += `<div class="col-12 mb-2"><strong>Título:</strong> ${data.title}</div>`;
  }
  if (data.year) {
    html += `<div class="col-12 mb-2"><strong>Año:</strong> ${data.year}</div>`;
  }
  if (data.faculty) {
    if (data.faculty.name) {
      html += `<div class="col-12 mb-2"><strong>Facultad:</strong> ${data.faculty.name} <span class="badge bg-success">Encontrada</span></div>`;
    } else if (typeof data.faculty === "string") {
      html += `<div class="col-12 mb-2"><strong>Facultad:</strong> ${data.faculty}</div>`;
    }
  }
  if (data.work_type) {
    if (data.work_type.name) {
      html += `<div class="col-12 mb-2"><strong>Tipo de Tesis:</strong> ${data.work_type.name} <span class="badge bg-success">Encontrado</span></div>`;
    } else if (typeof data.work_type === "string") {
      html += `<div class="col-12 mb-2"><strong>Tipo de Tesis:</strong> ${data.work_type}</div>`;
    }
  }
  if (data.authors && Array.isArray(data.authors) && data.authors.length > 0) {
    const authorNames = data.authors
      .map((author) => author.full_name || author.name || author)
      .filter(Boolean);
    if (authorNames.length > 0) {
      html += `<div class="col-12 mb-2"><strong>Autores encontrados:</strong> ${authorNames.join(
        ", "
      )} <span class="badge bg-success">${data.authors.length}</span></div>`;
    }
  }
  if (
    data.advisors &&
    Array.isArray(data.advisors) &&
    data.advisors.length > 0
  ) {
    const advisorNames = data.advisors
      .map((advisor) => advisor.full_name || advisor.name || advisor)
      .filter(Boolean);
    if (advisorNames.length > 0) {
      html += `<div class="col-12 mb-2"><strong>Asesores encontrados:</strong> ${advisorNames.join(
        ", "
      )} <span class="badge bg-success">${data.advisors.length}</span></div>`;
    }
  }
  if (data.jury && Array.isArray(data.jury) && data.jury.length > 0) {
    const juryNames = data.jury
      .map((jury) => jury.full_name || jury.name || jury)
      .filter(Boolean);
    if (juryNames.length > 0) {
      html += `<div class="col-12 mb-2"><strong>Jurados encontrados:</strong> ${juryNames.join(
        ", "
      )} <span class="badge bg-success">${data.jury.length}</span></div>`;
    }
  }
  if (
    data.abstracts &&
    Array.isArray(data.abstracts) &&
    data.abstracts.length > 0
  ) {
    html += `<div class="col-12 mb-2"><strong>Resúmenes encontrados:</strong> <span class="badge bg-info">${data.abstracts.length}</span></div>`;
  }

  if (data.new_values) {
    const newValues = data.new_values;
    let hasNewValues = false;
    let newValuesHtml = "";

    function escapeHtml(text) {
      const div = document.createElement("div");
      div.textContent = text;
      return div.innerHTML;
    }

    if (
      newValues.authors &&
      Array.isArray(newValues.authors) &&
      newValues.authors.length > 0
    ) {
      hasNewValues = true;
      const authorsList = newValues.authors
        .map(
          (author) =>
            `<button type="button" class="btn btn-sm btn-outline-warning me-1 mb-1 create-entity-btn" data-type="autor" data-name="${escapeHtml(
              author
            )}">
              <i class="fas fa-plus me-1"></i>${escapeHtml(author)}
            </button>`
        )
        .join("");
      newValuesHtml += `<div class="col-12 mb-2"><strong>Autores no encontrados:</strong><div class="mt-2">${authorsList}</div></div>`;
    }
    if (
      newValues.advisors &&
      Array.isArray(newValues.advisors) &&
      newValues.advisors.length > 0
    ) {
      hasNewValues = true;
      const advisorsList = newValues.advisors
        .map(
          (advisor) =>
            `<button type="button" class="btn btn-sm btn-outline-warning me-1 mb-1 create-entity-btn" data-type="asesor" data-name="${escapeHtml(
              advisor
            )}">
              <i class="fas fa-plus me-1"></i>${escapeHtml(advisor)}
            </button>`
        )
        .join("");
      newValuesHtml += `<div class="col-12 mb-2"><strong>Asesores no encontrados:</strong><div class="mt-2">${advisorsList}</div></div>`;
    }
    if (
      newValues.jury &&
      Array.isArray(newValues.jury) &&
      newValues.jury.length > 0
    ) {
      hasNewValues = true;
      const juryList = newValues.jury
        .map(
          (jury) =>
            `<button type="button" class="btn btn-sm btn-outline-warning me-1 mb-1 create-entity-btn" data-type="jurado" data-name="${escapeHtml(
              jury
            )}">
              <i class="fas fa-plus me-1"></i>${escapeHtml(jury)}
            </button>`
        )
        .join("");
      newValuesHtml += `<div class="col-12 mb-2"><strong>Jurados no encontrados:</strong><div class="mt-2">${juryList}</div></div>`;
    }
    if (newValues.faculty && typeof newValues.faculty === "string") {
      hasNewValues = true;
      const facultyEscaped = escapeHtml(newValues.faculty);
      newValuesHtml += `<div class="col-12 mb-2"><strong>Facultad no encontrada:</strong> 
        <button type="button" class="btn btn-sm btn-outline-warning ms-2 create-entity-btn" data-type="facultad" data-name="${facultyEscaped}">
          <i class="fas fa-plus me-1"></i>Crear "${facultyEscaped}"
        </button>
      </div>`;
    }
    if (newValues.work_type && typeof newValues.work_type === "string") {
      hasNewValues = true;
      const workTypeEscaped = escapeHtml(newValues.work_type);
      newValuesHtml += `<div class="col-12 mb-2"><strong>Tipo de tesis no encontrado:</strong> 
        <button type="button" class="btn btn-sm btn-outline-warning ms-2 create-entity-btn" data-type="tipo_tesis" data-name="${workTypeEscaped}">
          <i class="fas fa-plus me-1"></i>Crear "${workTypeEscaped}"
        </button>
      </div>`;
    }

    if (hasNewValues) {
      html += `<div class="col-12 mt-3"><div class="alert alert-warning"><strong><i class="fas fa-exclamation-triangle me-2"></i>Valores no encontrados en la base de datos:</strong></div>`;
      html += newValuesHtml;
      html += `</div>`;
    }
  }

  html += `
            </div>
        </div>
        <div class="modal-footer">
            <button type="button" class="btn btn-primary" data-bs-dismiss="modal">Entendido</button>
        </div>
    `;

  modalContent.html(html);

  modalContent.find(".create-entity-btn").on("click", function () {
    const entityType = $(this).data("type");
    const entityName = $(this).data("name");
    openCreateEntityModal(entityType, entityName);
  });

  window.extractedDataModalInstance = new bootstrap.Modal(modal[0], {
    backdrop: "static",
    keyboard: false,
  });
  window.extractedDataModalInstance.show();
}

/**
 * Inicializa la funcionalidad de preview de archivos PDF
 */
function initFilePreviews() {
  const fileInputs = [
    {
      id: "id_tesis_pdf",
      previewCardId: "tesis_pdf_preview_card",
      nameId: "tesis_pdf_name",
      viewerId: "tesis_pdf_viewer",
      emptyStateId: "tesis-empty-state",
      tabId: "tesis-tab",
      badgeId: "tesis-badge",
    },
    {
      id: "id_formulario_autorizacion_pdf",
      previewCardId: "formulario_autorizacion_pdf_preview_card",
      nameId: "formulario_autorizacion_pdf_name",
      viewerId: "formulario_autorizacion_pdf_viewer",
      emptyStateId: "autorizacion-empty-state",
      tabId: "autorizacion-tab",
      badgeId: "autorizacion-badge",
    },
    {
      id: "id_constancia_similitud_pdf",
      previewCardId: "constancia_similitud_pdf_preview_card",
      nameId: "constancia_similitud_pdf_name",
      viewerId: "constancia_similitud_pdf_viewer",
      emptyStateId: "similitud-empty-state",
      tabId: "similitud-tab",
      badgeId: "similitud-badge",
    },
    {
      id: "id_acta_conformidad_pdf",
      previewCardId: "acta_conformidad_pdf_preview_card",
      nameId: "acta_conformidad_pdf_name",
      viewerId: "acta_conformidad_pdf_viewer",
      emptyStateId: "conformidad-empty-state",
      tabId: "conformidad-tab",
      badgeId: "conformidad-badge",
    },
  ];

  fileInputs.forEach(function (fileConfig) {
    const input = document.getElementById(fileConfig.id);
    const previewCard = document.getElementById(fileConfig.previewCardId);
    const nameElement = document.getElementById(fileConfig.nameId);
    const viewerElement = document.getElementById(fileConfig.viewerId);
    const emptyState = document.getElementById(fileConfig.emptyStateId);
    const tabButton = document.getElementById(fileConfig.tabId);
    const badge = document.getElementById(fileConfig.badgeId);

    if (!input || !previewCard || !nameElement || !viewerElement) return;

    // Función para actualizar el estado visual
    function updateFileState(hasFile) {
      if (hasFile) {
        previewCard.style.display = "block";
        if (emptyState) emptyState.style.display = "none";
        if (badge) badge.style.display = "inline-block";
      } else {
        previewCard.style.display = "none";
        if (emptyState) emptyState.style.display = "flex";
        if (badge) badge.style.display = "none";
      }
    }

    // Inicializar estado vacío
    updateFileState(false);

    // Manejar cambio de archivo
    input.addEventListener("change", function () {
      if (this.files && this.files.length > 0) {
        const file = this.files[0];
        const fileName = file.name;
        const fileUrl = URL.createObjectURL(file);

        // Mostrar la tarjeta de previsualización
        nameElement.textContent = fileName;

        // Cargar el PDF en el iframe con parámetros de zoom
        // Agregar parámetros para mejor visualización
        const pdfUrl = fileUrl + "#zoom=page-fit&toolbar=1&navpanes=1";
        viewerElement.src = pdfUrl;

        // Limpiar URL anterior si existe
        if (viewerElement.dataset.objectUrl) {
          URL.revokeObjectURL(viewerElement.dataset.objectUrl);
        }
        viewerElement.dataset.objectUrl = fileUrl;

        // Actualizar estado visual
        updateFileState(true);

        // Activar el tab correspondiente
        if (tabButton) {
          const tab = new bootstrap.Tab(tabButton);
          tab.show();
        }
      } else {
        updateFileState(false);
        if (viewerElement.dataset.objectUrl) {
          URL.revokeObjectURL(viewerElement.dataset.objectUrl);
          delete viewerElement.dataset.objectUrl;
        }
        viewerElement.src = "";
      }
    });

    // Manejar botón de eliminar
    const removeBtn = previewCard.querySelector(
      `.pdf-remove-btn[data-input="${fileConfig.id}"]`
    );
    if (removeBtn) {
      removeBtn.addEventListener("click", function () {
        input.value = "";
        updateFileState(false);
        if (viewerElement.dataset.objectUrl) {
          URL.revokeObjectURL(viewerElement.dataset.objectUrl);
          delete viewerElement.dataset.objectUrl;
        }
        viewerElement.src = "";
      });
    }

    // Manejar archivos existentes (para edición)
    if (input.dataset.existingFile === "true") {
      const fileName = input.dataset.existingFileName || "Archivo existente";
      const fileUrl = input.dataset.existingFileUrl;

      if (fileName && fileName !== "None") {
        nameElement.textContent = fileName.split("/").pop() || fileName;
      }

      if (fileUrl && fileUrl !== "None") {
        // Agregar parámetros para mejor visualización del PDF
        const pdfUrl = fileUrl + "#zoom=page-fit&toolbar=1&navpanes=1";
        viewerElement.src = pdfUrl;
      }

      updateFileState(true);

      // Activar el tab correspondiente si hay archivo
      if (tabButton && fileUrl && fileUrl !== "None") {
        // Pequeño delay para asegurar que el tab se active correctamente
        setTimeout(function () {
          const tab = new bootstrap.Tab(tabButton);
          tab.show();
        }, 100);
      }
    }
  });
}

/**
 * Inicializa el manejo dinámico del formset de resúmenes
 */
function initResumenFormset() {
  const formsetContainer = $("#resumen-formset");
  const addButton = $("#add-resumen");
  const totalFormsInput = $("#id_resumen_set-TOTAL_FORMS");
  const form = document.getElementById("tesis-form");

  if (!formsetContainer.length || !addButton.length) return;

  const idiomaTemplate = $("#idioma-template").find("select").first();

  function updateFormCount() {
    // Contar TODOS los formularios (incluyendo los marcados para eliminar)
    const totalForms = formsetContainer.find(".resumen-form").length;
    if (totalFormsInput.length) {
      totalFormsInput.val(totalForms);
    }
  }

  function updateFormNames() {
    // Actualizar TODOS los formularios con índices secuenciales (0, 1, 2, ...)
    // Django necesita índices secuenciales para procesar correctamente el formset
    formsetContainer.find(".resumen-form").each(function (index) {
      const formElement = $(this);

      // Actualizar todos los campos del formulario
      formElement.find("input, select, textarea").each(function () {
        const $field = $(this);
        const name = $field.attr("name");

        if (name) {
          // Reemplazar el índice en el nombre del campo
          // Formato esperado: resumen_set-0-idioma, resumen_set-1-contenido, etc.
          const newName = name.replace(
            /resumen_set-\d+-/,
            `resumen_set-${index}-`
          );
          $field.attr("name", newName);

          // Actualizar el ID también
          const newId = `id_${newName.replace(/\[/g, "_").replace(/\]/g, "")}`;
          $field.attr("id", newId);
        }
      });
    });

    // Actualizar el contador total
    updateFormCount();
  }

  // Actualizar nombres e índices antes de enviar el formulario
  if (form) {
    form.addEventListener("submit", function () {
      updateFormNames();
    });
  }

  addButton.on("click", function () {
    const lastForm = formsetContainer.find(".resumen-form").last();

    if (!lastForm.length) return;

    const lastIdiomaSelect = lastForm.find('select[name$="-idioma"]');
    if (
      lastIdiomaSelect.length &&
      lastIdiomaSelect.hasClass("select2-hidden-accessible")
    ) {
      try {
        lastIdiomaSelect.select2("destroy");
      } catch (e) {}
    }

    const newForm = lastForm.clone(true, true);

    newForm.find('input[type="text"], textarea').val("");
    newForm.find("select").val("");

    newForm.find(".select2-container").remove();
    newForm.find("select").removeClass("select2-hidden-accessible");
    newForm.find("select").removeAttr("data-select2-id");
    newForm.find("select").removeAttr("aria-hidden");
    newForm.find("select").removeAttr("tabindex");

    newForm.removeClass("last-form");
    lastForm.removeClass("last-form");
    newForm.addClass("last-form");

    // Obtener el siguiente índice basado en el número actual de formularios
    const currentFormCount = formsetContainer.find(".resumen-form").length;
    const newIndex = currentFormCount;

    // Actualizar todos los campos del nuevo formulario
    newForm.find("input, select, textarea").each(function () {
      const $field = $(this);
      const name = $field.attr("name");

      if (name) {
        // Reemplazar el índice en el nombre
        const newName = name.replace(
          /resumen_set-\d+-/,
          `resumen_set-${newIndex}-`
        );
        $field.attr("name", newName);

        // Actualizar el ID
        const newId = `id_${newName.replace(/\[/g, "_").replace(/\]/g, "")}`;
        $field.attr("id", newId);

        // Limpiar valores (excepto campos ocultos como id y DELETE)
        if ($field.attr("type") !== "hidden") {
          if ($field.is("input[type='text'], textarea")) {
            $field.val("");
          } else if ($field.is("select")) {
            $field.val("");
          }
        }
      }
    });

    // Remover el campo DELETE y el botón de eliminar del nuevo formulario
    // (solo los formularios nuevos no tienen DELETE)
    newForm.find('input[name$="-DELETE"]').remove();
    newForm.find(".delete-resumen").parent().remove();

    // Asegurarse de que el campo id esté vacío (formulario nuevo)
    const idField = newForm.find('input[name$="-id"]');
    if (idField.length) {
      idField.val("");
    }

    formsetContainer.append(newForm);

    if (
      lastIdiomaSelect.length &&
      !lastIdiomaSelect.hasClass("select2-hidden-accessible")
    ) {
      lastIdiomaSelect.select2({
        theme: "bootstrap-5",
        width: "100%",
      });
    }

    const newIdiomaSelect = newForm.find("select.select2");
    if (newIdiomaSelect.length) {
      newIdiomaSelect.select2({
        theme: "bootstrap-5",
        width: "100%",
      });
    }

    updateFormCount();

    newForm[0].scrollIntoView({ behavior: "smooth", block: "nearest" });
  });

  formsetContainer.on("click", ".delete-resumen", function () {
    const form = $(this).closest(".resumen-form");
    const deleteInput = form.find('input[name$="-DELETE"]');
    const idField = form.find('input[name$="-id"]');
    const hasId = idField.length && idField.val() && idField.val() !== "";

    if (hasId) {
      // Formulario existente: marcar para eliminar pero mantenerlo en el DOM
      if (deleteInput.length) {
        deleteInput.val("on");
      } else {
        // Crear el campo DELETE si no existe
        const deleteInputName = idField.attr("name").replace("-id", "-DELETE");
        form.append(
          `<input type="hidden" name="${deleteInputName}" value="on">`
        );
      }
      form.hide();
      // Actualizar nombres para mantener índices secuenciales
      updateFormNames();
    } else {
      // Formulario nuevo: simplemente eliminarlo
      form.remove();
      updateFormNames();
    }
  });

  // Inicializar el contador al cargar
  updateFormCount();

  formsetContainer.find("select.select2").each(function () {
    if (!$(this).hasClass("select2-hidden-accessible")) {
      $(this).select2({
        theme: "bootstrap-5",
        width: "100%",
      });
    }
  });
}

/**
 * Inicializa la validación del formulario
 */
function initFormValidation() {
  const form = document.getElementById("tesis-form");

  if (!form) return;

  form.addEventListener(
    "submit",
    function (event) {
      let hasErrors = false;
      const errors = [];

      form.classList.add("was-validated");

      // Validar campos del formulario
      if (!form.checkValidity()) {
        event.preventDefault();
        event.stopPropagation();
        hasErrors = true;

        // Recopilar errores de campos inválidos (evitar duplicados)
        const invalidFields = form.querySelectorAll(":invalid");
        const seenErrors = new Set();

        invalidFields.forEach(function (field) {
          // Obtener el label del campo
          let label = "Campo";
          if (field.labels && field.labels.length > 0) {
            label = field.labels[0].textContent.trim();
          } else if (field.getAttribute("name")) {
            // Intentar obtener el label desde el atributo name
            const nameAttr = field.getAttribute("name");
            const labelElement = form.querySelector(`label[for="${field.id}"]`);
            if (labelElement) {
              label = labelElement.textContent.trim();
            } else {
              label = nameAttr
                .replace(/_/g, " ")
                .replace(/\b\w/g, (l) => l.toUpperCase());
            }
          }

          let errorMessage = "";
          if (field.validity.valueMissing) {
            errorMessage = `${label}: Este campo es requerido`;
          } else if (field.validity.typeMismatch) {
            errorMessage = `${label}: Formato inválido`;
          } else if (field.validity.patternMismatch) {
            errorMessage = `${label}: No cumple con el formato requerido`;
          } else if (field.validationMessage) {
            errorMessage = `${label}: ${field.validationMessage}`;
          }

          // Evitar duplicados
          if (errorMessage && !seenErrors.has(errorMessage)) {
            seenErrors.add(errorMessage);
            errors.push(errorMessage);
          }
        });
      }

      // Validar resúmenes
      const resumenForms = $("#resumen-formset .resumen-form");
      let hasValidResumen = false;

      resumenForms.each(function () {
        // Verificar que el formulario no esté marcado para eliminar
        const deleteInput = $(this).find('input[name$="-DELETE"]');
        const isMarkedForDelete =
          deleteInput.length > 0 && deleteInput.val() === "on";

        // Si está marcado para eliminar, saltarlo
        if (isMarkedForDelete) {
          return true; // continue
        }

        // Obtener valores directamente del DOM (funciona aunque el tab esté inactivo)
        const idiomaSelect = $(this).find('select[name$="-idioma"]');
        const contenidoTextarea = $(this).find('textarea[name$="-contenido"]');

        const idioma = idiomaSelect.val();
        const contenido = contenidoTextarea.val();

        // Verificar que tenga ambos campos válidos
        if (idioma && contenido && contenido.trim() !== "") {
          hasValidResumen = true;
          return false; // break
        }
      });

      if (!hasValidResumen) {
        event.preventDefault();
        hasErrors = true;
        errors.push(
          "Resumen requerido: Por favor, agregue al menos un resumen con idioma y contenido."
        );
      }

      // Mostrar errores en toasts
      if (hasErrors && errors.length > 0) {
        // Verificar si showToast está disponible (definida en alerts.js)
        if (typeof showToast !== "undefined") {
          // Si hay muchos errores, mostrar un resumen primero
          if (errors.length > 5) {
            showToast(
              `Hay ${errors.length} errores en el formulario. Revise los campos marcados.`,
              "error"
            );

            // Mostrar los primeros 5 errores con delay más corto
            errors.slice(0, 5).forEach(function (error, index) {
              setTimeout(function () {
                showToast(error, "error");
              }, (index + 1) * 2500); // Delay de 2.5 segundos entre cada toast
            });
          } else {
            // Mostrar cada error en un toast con delay progresivo
            errors.forEach(function (error, index) {
              setTimeout(function () {
                showToast(error, "error");
              }, index * 2500); // Delay de 2.5 segundos entre cada toast
            });
          }
        } else if (typeof Swal !== "undefined") {
          // Fallback a modal si showToast no está disponible
          Swal.fire({
            icon: "error",
            title: "Errores en el formulario",
            html:
              "<ul style='text-align: left; margin-top: 1rem;'><li>" +
              errors.join("</li><li>") +
              "</li></ul>",
            confirmButtonText: "Entendido",
          });
        } else {
          alert("Errores:\n" + errors.join("\n"));
        }
      }
    },
    false
  );
}

/**
 * Inicializa los modales de creación de entidades
 */
function initCreateEntityModals() {
  $("#btn-save-autor").on("click", function () {
    createAutor();
  });

  $("#btn-save-asesor").on("click", function () {
    createAsesor();
  });

  $("#btn-save-jurado").on("click", function () {
    createJurado();
  });

  $("#btn-save-facultad").on("click", function () {
    createFacultad();
  });

  $("#btn-save-tipo-tesis").on("click", function () {
    createTipoTesis();
  });
}

/**
 * Abre el modal de creación de entidad correspondiente
 */
function openCreateEntityModal(entityType, entityName) {
  let modalId = "";
  let nameFieldId = "";

  switch (entityType) {
    case "autor":
      modalId = "#createAutorModal";
      nameFieldId = "#autor-nombres";
      const autorParts = splitFullName(entityName);
      $("#autor-nombres").val(autorParts.nombres);
      $("#autor-apellidos").val(autorParts.apellidos);
      break;
    case "asesor":
      modalId = "#createAsesorModal";
      nameFieldId = "#asesor-nombres";
      const asesorParts = splitFullName(entityName);
      $("#asesor-nombres").val(asesorParts.nombres);
      $("#asesor-apellidos").val(asesorParts.apellidos);
      break;
    case "jurado":
      modalId = "#createJuradoModal";
      nameFieldId = "#jurado-nombres";
      const juradoParts = splitFullName(entityName);
      $("#jurado-nombres").val(juradoParts.nombres);
      $("#jurado-apellidos").val(juradoParts.apellidos);
      break;
    case "facultad":
      modalId = "#createFacultadModal";
      nameFieldId = "#facultad-nombre";
      $("#facultad-nombre").val(entityName);
      break;
    case "tipo_tesis":
      modalId = "#createTipoTesisModal";
      nameFieldId = "#tipo-tesis-nombre";
      $("#tipo-tesis-nombre").val(entityName);
      break;
    default:
      console.error("Tipo de entidad desconocido:", entityType);
      return;
  }

  $(modalId).data("entity-type", entityType);
  $(modalId).data("entity-name", entityName);

  const createModalElement = document.querySelector(modalId);

  const createModal = new bootstrap.Modal(createModalElement, {
    backdrop: "static",
    keyboard: true,
  });

  $(modalId)
    .off("hidden.bs.modal.create-entity")
    .on("hidden.bs.modal.create-entity", function () {
      if (window.extractedDataModalInstance) {
        setTimeout(() => {
          const extractedModal = document.getElementById("extractedDataModal");
          if (
            extractedModal &&
            extractedModal.querySelector(".create-entity-btn")
          ) {
            try {
              if (!extractedModal.classList.contains("show")) {
                window.extractedDataModalInstance.show();
              }
            } catch (e) {
              console.log("Recreando instancia del modal de extracción");
              window.extractedDataModalInstance = new bootstrap.Modal(
                extractedModal,
                {
                  backdrop: "static",
                  keyboard: false,
                }
              );
              window.extractedDataModalInstance.show();
            }
          }
        }, 300);
      }
    });

  createModal.show();

  setTimeout(() => {
    $(nameFieldId).focus();
  }, 300);
}

function splitFullName(fullName) {
  const parts = fullName.trim().split(/\s+/);
  if (parts.length === 1) {
    return { nombres: parts[0], apellidos: "" };
  } else if (parts.length === 2) {
    return { nombres: parts[0], apellidos: parts[1] };
  } else {
    const apellidos = parts[parts.length - 1];
    const nombres = parts.slice(0, -1).join(" ");
    return { nombres, apellidos };
  }
}

/**
 * Crea un nuevo autor vía AJAX
 */
function createAutor() {
  const nombres = $("#autor-nombres").val().trim();
  const apellidos = $("#autor-apellidos").val().trim();
  const dni = $("#autor-dni").val().trim();
  const email = $("#autor-email").val().trim();

  if (!nombres || !apellidos || !dni || !email) {
    showError("Por favor, complete todos los campos obligatorios.");
    return;
  }

  if (dni.length !== 8 || !/^\d{8}$/.test(dni)) {
    showError("El DNI debe tener 8 dígitos numéricos.");
    return;
  }

  const btnSave = $("#btn-save-autor");
  btnSave.prop("disabled", true);
  btnSave.html('<i class="fas fa-spinner fa-spin me-2"></i>Guardando...');

  const csrftoken = document.querySelector("[name=csrfmiddlewaretoken]").value;

  fetch("/api/autores/crear/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": csrftoken,
    },
    body: JSON.stringify({
      nombres: nombres,
      apellidos: apellidos,
      dni: dni,
      email: email,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      btnSave.prop("disabled", false);
      btnSave.html('<i class="fas fa-save me-2"></i>Guardar');

      if (data.status === "success") {
        const modal = bootstrap.Modal.getInstance(
          document.getElementById("createAutorModal")
        );
        if (modal) modal.hide();

        $("#form-create-autor")[0].reset();

        updateSelectOption(
          "#id_autores",
          data.autor.id,
          data.autor.nombre_completo
        );

        showSuccess("Autor creado correctamente.");
      } else {
        showError(data.message || "Error al crear el autor.");
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      btnSave.prop("disabled", false);
      btnSave.html('<i class="fas fa-save me-2"></i>Guardar');
      showError("Error al crear el autor. Por favor, intente nuevamente.");
    });
}

/**
 * Crea un nuevo asesor vía AJAX
 */
function createAsesor() {
  const nombres = $("#asesor-nombres").val().trim();
  const apellidos = $("#asesor-apellidos").val().trim();
  const dni = $("#asesor-dni").val().trim();
  const email = $("#asesor-email").val().trim();
  const orcid = $("#asesor-orcid").val().trim();

  if (!nombres || !apellidos || !dni || !email) {
    showError("Por favor, complete todos los campos obligatorios.");
    return;
  }

  if (dni.length !== 8 || !/^\d{8}$/.test(dni)) {
    showError("El DNI debe tener 8 dígitos numéricos.");
    return;
  }

  const btnSave = $("#btn-save-asesor");
  btnSave.prop("disabled", true);
  btnSave.html('<i class="fas fa-spinner fa-spin me-2"></i>Guardando...');

  const csrftoken = document.querySelector("[name=csrfmiddlewaretoken]").value;

  fetch("/api/asesores/crear/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": csrftoken,
    },
    body: JSON.stringify({
      nombres: nombres,
      apellidos: apellidos,
      dni: dni,
      email: email,
      orcid: orcid || null,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      btnSave.prop("disabled", false);
      btnSave.html('<i class="fas fa-save me-2"></i>Guardar');

      if (data.status === "success") {
        const modal = bootstrap.Modal.getInstance(
          document.getElementById("createAsesorModal")
        );
        if (modal) modal.hide();

        $("#form-create-asesor")[0].reset();

        updateSelectOption(
          "#id_asesores",
          data.asesor.id,
          data.asesor.nombre_completo
        );

        showSuccess("Asesor creado correctamente.");
      } else {
        showError(data.message || "Error al crear el asesor.");
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      btnSave.prop("disabled", false);
      btnSave.html('<i class="fas fa-save me-2"></i>Guardar');
      showError("Error al crear el asesor. Por favor, intente nuevamente.");
    });
}

/**
 * Crea un nuevo jurado vía AJAX
 */
function createJurado() {
  const nombres = $("#jurado-nombres").val().trim();
  const apellidos = $("#jurado-apellidos").val().trim();
  const dni = $("#jurado-dni").val().trim();
  const email = $("#jurado-email").val().trim();
  const especialidad = $("#jurado-especialidad").val().trim();
  const grado = $("#jurado-grado").val().trim();
  const institucion = $("#jurado-institucion").val().trim();

  if (!nombres || !apellidos || !especialidad || !grado || !institucion) {
    showError("Por favor, complete todos los campos obligatorios.");
    return;
  }

  if (dni && (dni.length !== 8 || !/^\d{8}$/.test(dni))) {
    showError("El DNI debe tener 8 dígitos numéricos.");
    return;
  }

  const btnSave = $("#btn-save-jurado");
  btnSave.prop("disabled", true);
  btnSave.html('<i class="fas fa-spinner fa-spin me-2"></i>Guardando...');

  const csrftoken = document.querySelector("[name=csrfmiddlewaretoken]").value;

  fetch("/api/jurados/crear/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": csrftoken,
    },
    body: JSON.stringify({
      nombres: nombres,
      apellidos: apellidos,
      dni: dni || null,
      email: email || null,
      especialidad: especialidad,
      grado: grado,
      institucion: institucion,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      btnSave.prop("disabled", false);
      btnSave.html('<i class="fas fa-save me-2"></i>Guardar');

      if (data.status === "success") {
        const modal = bootstrap.Modal.getInstance(
          document.getElementById("createJuradoModal")
        );
        if (modal) modal.hide();

        $("#form-create-jurado")[0].reset();

        updateSelectOption(
          "#id_jurados",
          data.jurado.id,
          data.jurado.nombre_completo
        );

        showSuccess("Jurado creado correctamente.");
      } else {
        showError(data.message || "Error al crear el jurado.");
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      btnSave.prop("disabled", false);
      btnSave.html('<i class="fas fa-save me-2"></i>Guardar');
      showError("Error al crear el jurado. Por favor, intente nuevamente.");
    });
}

/**
 * Crea una nueva facultad vía AJAX
 */
function createFacultad() {
  const nombre = $("#facultad-nombre").val().trim();

  if (!nombre) {
    showError("Por favor, ingrese el nombre de la facultad.");
    return;
  }

  const btnSave = $("#btn-save-facultad");
  btnSave.prop("disabled", true);
  btnSave.html('<i class="fas fa-spinner fa-spin me-2"></i>Guardando...');

  const csrftoken = document.querySelector("[name=csrfmiddlewaretoken]").value;

  fetch("/api/facultades/crear/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": csrftoken,
    },
    body: JSON.stringify({
      name: nombre,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      btnSave.prop("disabled", false);
      btnSave.html('<i class="fas fa-save me-2"></i>Guardar');

      if (data.status === "success") {
        const modal = bootstrap.Modal.getInstance(
          document.getElementById("createFacultadModal")
        );
        if (modal) modal.hide();

        $("#form-create-facultad")[0].reset();

        updateSelectOption(
          "#id_facultad",
          data.facultad.id,
          data.facultad.nombre
        );

        showSuccess("Facultad creada correctamente.");
      } else {
        showError(data.message || "Error al crear la facultad.");
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      btnSave.prop("disabled", false);
      btnSave.html('<i class="fas fa-save me-2"></i>Guardar');
      showError("Error al crear la facultad. Por favor, intente nuevamente.");
    });
}

/**
 * Crea un nuevo tipo de tesis vía AJAX
 */
function createTipoTesis() {
  const nombre = $("#tipo-tesis-nombre").val().trim();

  if (!nombre) {
    showError("Por favor, ingrese el nombre del tipo de tesis.");
    return;
  }

  const btnSave = $("#btn-save-tipo-tesis");
  btnSave.prop("disabled", true);
  btnSave.html('<i class="fas fa-spinner fa-spin me-2"></i>Guardando...');

  const csrftoken = document.querySelector("[name=csrfmiddlewaretoken]").value;

  fetch("/api/tipos-tesis/crear/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": csrftoken,
    },
    body: JSON.stringify({
      name: nombre,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      btnSave.prop("disabled", false);
      btnSave.html('<i class="fas fa-save me-2"></i>Guardar');

      if (data.status === "success") {
        const modal = bootstrap.Modal.getInstance(
          document.getElementById("createTipoTesisModal")
        );
        if (modal) modal.hide();

        $("#form-create-tipo-tesis")[0].reset();

        updateSelectOption("#id_tipo", data.tipo.id, data.tipo.nombre);

        showSuccess("Tipo de tesis creado correctamente.");
      } else {
        showError(data.message || "Error al crear el tipo de tesis.");
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      btnSave.prop("disabled", false);
      btnSave.html('<i class="fas fa-save me-2"></i>Guardar');
      showError(
        "Error al crear el tipo de tesis. Por favor, intente nuevamente."
      );
    });
}

/**
 * Actualiza un select agregando una nueva opción y seleccionándola
 */
function updateSelectOption(selectId, value, text) {
  const select = $(selectId);
  if (!select.length) return;

  const existingOption = select.find(`option[value="${value}"]`);
  if (existingOption.length) {
    select.val(value).trigger("change");
    return;
  }

  const option = new Option(text, value, true, true);
  select.append(option).trigger("change");
}

/**
 * Muestra un mensaje de éxito
 */
function showSuccess(message) {
  if (typeof Swal !== "undefined") {
    Swal.fire({
      icon: "success",
      title: "Éxito",
      text: message,
      timer: 2000,
      showConfirmButton: false,
    });
  } else {
    alert(message);
  }
}

/**
 * Muestra un mensaje de error
 */
function showError(message) {
  if (typeof Swal !== "undefined") {
    Swal.fire({
      icon: "error",
      title: "Error",
      text: message,
      confirmButtonText: "Entendido",
    });
  } else {
    alert(message);
  }
}

/**
 * Inicializa la funcionalidad para subir todos los PDFs de una vez
 */
function initUploadAllPDFs() {
  const btnUploadAll = document.getElementById("btn-upload-all-pdfs");
  const inputUploadAll = document.getElementById("upload-all-pdfs-input");

  if (!btnUploadAll || !inputUploadAll) return;

  btnUploadAll.addEventListener("click", function () {
    inputUploadAll.click();
  });

  inputUploadAll.addEventListener("change", function (e) {
    const files = Array.from(e.target.files);
    if (files.length === 0) return;

    distributePDFs(files);

    inputUploadAll.value = "";
  });
}

/**
 * Distribuye los archivos PDF a los campos correspondientes según su nombre
 */
function distributePDFs(files) {
  const fieldMapping = [
    {
      keywords: [
        "tesis",
        "thesis",
        "trabajo",
        "investigacion",
        "investigación",
      ],
      fieldId: "id_tesis_pdf",
      fieldName: "Tesis",
      priority: 1,
    },
    {
      keywords: [
        "constancia de similitud",
        "similitud",
        "similarity",
        "similitude",
        "turnitin",
        "urkund",
        "plagio",
      ],
      fieldId: "id_constancia_similitud_pdf",
      fieldName: "Constancia de Similitud",
      priority: 2,
    },
    {
      keywords: [
        "constancia de conformidad",
        "acta de conformidad",
        "conformidad",
        "conformity",
        "acta",
        "minute",
        "aprobacion",
        "aprobación",
        "approval",
      ],
      fieldId: "id_acta_conformidad_pdf",
      fieldName: "Acta de Conformidad",
      priority: 3,
    },
    {
      keywords: [
        "formulario de autorizacion",
        "formulario de autorización",
        "autorizacion",
        "autorización",
        "authorization",
        "formulario",
        "form",
      ],
      fieldId: "id_formulario_autorizacion_pdf",
      fieldName: "Formulario de Autorización",
      priority: 4,
    },
  ];

  const assignedFiles = [];
  const unassignedFiles = [];

  files.forEach((file) => {
    const fileName = file.name.toLowerCase();
    let bestMatch = null;
    let bestScore = 0;

    for (const mapping of fieldMapping) {
      let score = 0;
      let matched = false;

      for (const keyword of mapping.keywords) {
        const keywordLower = keyword.toLowerCase();
        if (fileName.includes(keywordLower)) {
          matched = true;
          score = Math.max(score, keywordLower.length);
        }
      }

      if (matched && score > bestScore) {
        bestScore = score;
        bestMatch = mapping;
      }
    }

    if (bestMatch) {
      const fieldInput = document.getElementById(bestMatch.fieldId);
      if (fieldInput) {
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);

        fieldInput.files = dataTransfer.files;

        const changeEvent = new Event("change", { bubbles: true });
        fieldInput.dispatchEvent(changeEvent);

        assignedFiles.push({
          file: file.name,
          field: bestMatch.fieldName,
        });
      } else {
        unassignedFiles.push(file.name);
      }
    } else {
      unassignedFiles.push(file.name);
    }
  });

  showUploadResults(assignedFiles, unassignedFiles);
}

/**
 * Muestra los resultados de la distribución de archivos
 */
function showUploadResults(assignedFiles, unassignedFiles) {
  let message = "";

  if (assignedFiles.length > 0) {
    message += `<strong>Archivos asignados correctamente:</strong><br>`;
    assignedFiles.forEach((item) => {
      message += `✓ ${item.file} → ${item.field}<br>`;
    });
    message += "<br>";
  }

  if (unassignedFiles.length > 0) {
    message += `<strong class="text-warning">Archivos no asignados (asígnalos manualmente):</strong><br>`;
    unassignedFiles.forEach((fileName) => {
      message += `⚠ ${fileName}<br>`;
    });
    message +=
      "<br><small>El sistema no pudo identificar automáticamente estos archivos. Por favor, asígnalos manualmente.</small>";
  }

  if (typeof Swal !== "undefined") {
    Swal.fire({
      icon: assignedFiles.length > 0 ? "success" : "info",
      title:
        assignedFiles.length > 0
          ? "Archivos asignados"
          : "Algunos archivos no se pudieron asignar",
      html: message,
      confirmButtonText: "Entendido",
    });
  } else {
    alert(message.replace(/<[^>]*>/g, ""));
  }
}
