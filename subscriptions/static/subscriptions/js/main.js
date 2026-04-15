function csrfToken() {
  return document.querySelector('meta[name="csrf-token"]').getAttribute('content');
}

function renderDashboardChart() {
  const canvas = document.getElementById('categoryChart');
  if (!canvas || !window.categoryBreakdown) return;

  const labels = window.categoryBreakdown.map((item) => item.label);
  const values = window.categoryBreakdown.map((item) => Number(item.value));
  new Chart(canvas, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: ['#198754', '#0dcaf0', '#ffc107', '#dc3545', '#6f42c1', '#20c997', '#fd7e14', '#0d6efd'],
        borderWidth: 2,
        borderColor: '#ffffff'
      }]
    },
    options: {
      plugins: {
        legend: { position: 'bottom' }
      }
    }
  });
}

function initSubscriptionPage() {
  let page = 1;
  let numPages = 1;
  const modalElement = document.getElementById('subscriptionModal');
  const modal = new bootstrap.Modal(modalElement);

  function money(value) {
    return `Rs. ${Number(value).toFixed(2)}`;
  }

  function currentFilters() {
    return {
      search: $('#searchBox').val(),
      status: $('#statusFilter').val(),
      category: $('#categoryFilter').val(),
      page
    };
  }

  function loadSubscriptions() {
    $.get('/api/subscriptions/', currentFilters(), function (data) {
      const rows = data.subscriptions.map((item) => {
        const badges = [
          item.is_due_soon ? '<span class="badge text-bg-warning">Renewal alert</span>' : '',
          item.is_unused ? '<span class="badge text-bg-success">Unused</span>' : ''
        ].join(' ');
        const priceChange = item.price.has_price_increase
          ? `+${Number(item.price.increase_percent).toFixed(1)}%<br><small>${money(item.price.previous_monthly_cost)} to ${money(item.monthly_cost)}</small>`
          : '<span class="muted-copy">No change</span>';
        return `
          <tr>
            <td><input class="sim-check" type="checkbox" value="${item.id}"></td>
            <td><strong>${item.service_name}</strong><br><small>${item.plan_name || 'Standard plan'} ${badges}</small></td>
            <td>${item.category}</td>
            <td>${money(item.monthly_cost)}</td>
            <td><span class="score-pill small-pill">${item.cancellation.score}%</span><br><small>${item.cancellation.label}</small></td>
            <td>${item.renewal_date}<br><small>${item.days_until_renewal} days</small></td>
            <td>${priceChange}</td>
            <td>${item.last_used_at || 'Never'}<br><small>${item.usage_count} uses</small></td>
            <td class="text-end">
              <button class="btn btn-outline-success btn-sm mark-used" data-id="${item.id}">Used</button>
              <button class="btn btn-outline-dark btn-sm edit-sub" data-id="${item.id}">Edit</button>
              <button class="btn btn-outline-danger btn-sm delete-sub" data-id="${item.id}">Delete</button>
            </td>
          </tr>
        `;
      }).join('');
      $('#subscriptionRows').html(rows || '<tr><td colspan="9" class="text-center py-4">No subscriptions found.</td></tr>');
      page = data.page;
      numPages = data.num_pages || 1;
      $('#resultCount').text(`${data.total} result(s), page ${page} of ${numPages}`);
      $('#prevPage').prop('disabled', page <= 1);
      $('#nextPage').prop('disabled', page >= numPages);
      runSimulator();
    });
  }

  function formPayload() {
    return {
      service_name: $('#id_service_name').val(),
      category: $('#id_category').val(),
      plan_name: $('#id_plan_name').val(),
      monthly_cost: $('#id_monthly_cost').val(),
      previous_monthly_cost: $('#id_previous_monthly_cost').val(),
      price_changed_on: $('#id_price_changed_on').val(),
      billing_cycle: $('#id_billing_cycle').val(),
      renewal_date: $('#id_renewal_date').val(),
      payment_method: $('#id_payment_method').val(),
      auto_renew: $('#id_auto_renew').is(':checked'),
      last_used_at: $('#id_last_used_at').val(),
      usage_count: $('#id_usage_count').val(),
      notes: $('#id_notes').val(),
      is_active: $('#id_is_active').is(':checked')
    };
  }

  function fillForm(item) {
    $('#subscriptionId').val(item.id || '');
    $('#id_service_name').val(item.service_name || '');
    $('#id_category').val(item.category_value || 'other');
    $('#id_plan_name').val(item.plan_name || '');
    $('#id_monthly_cost').val(item.monthly_cost || '');
    $('#id_previous_monthly_cost').val(item.previous_monthly_cost || '');
    $('#id_price_changed_on').val(item.price_changed_on || '');
    $('#id_billing_cycle').val(item.billing_cycle_value || 'monthly');
    $('#id_renewal_date').val(item.renewal_date || '');
    $('#id_payment_method').val(item.payment_method || '');
    $('#id_auto_renew').prop('checked', item.auto_renew !== false);
    $('#id_last_used_at').val(item.last_used_at || '');
    $('#id_usage_count').val(item.usage_count || 0);
    $('#id_notes').val(item.notes || '');
    $('#id_is_active').prop('checked', item.is_active !== false);
    $('#formErrors').addClass('d-none').empty();
  }

  function showErrors(errors) {
    const html = Object.keys(errors).map((field) => `<div><strong>${field}</strong>: ${errors[field].join(', ')}</div>`).join('');
    $('#formErrors').removeClass('d-none').html(html || 'Please check the form values.');
  }

  $('#searchBox, #statusFilter, #categoryFilter').on('input change', function () {
    page = 1;
    loadSubscriptions();
  });

  $('#prevPage').on('click', function () {
    if (page > 1) {
      page -= 1;
      loadSubscriptions();
    }
  });

  $('#nextPage').on('click', function () {
    if (page < numPages) {
      page += 1;
      loadSubscriptions();
    }
  });

  $('[data-bs-target="#subscriptionModal"]').on('click', function () {
    $('#subscriptionForm')[0].reset();
    fillForm({ auto_renew: true, is_active: true, usage_count: 0 });
  });

  $('#subscriptionForm').on('submit', function (event) {
    event.preventDefault();
    const id = $('#subscriptionId').val();
    const payload = formPayload();
    const request = id
      ? $.ajax({
          url: `/api/subscriptions/${id}/`,
          method: 'PUT',
          contentType: 'application/json',
          headers: { 'X-CSRFToken': csrfToken() },
          data: JSON.stringify(payload)
        })
      : $.ajax({
          url: '/api/subscriptions/',
          method: 'POST',
          headers: { 'X-CSRFToken': csrfToken() },
          data: payload
        });

    request.done(function () {
      modal.hide();
      loadSubscriptions();
    }).fail(function (xhr) {
      showErrors(xhr.responseJSON ? xhr.responseJSON.errors : {});
    });
  });

  $('#subscriptionRows').on('click', '.edit-sub', function () {
    const id = $(this).data('id');
    $.get(`/api/subscriptions/${id}/`, function (data) {
      fillForm(data.subscription);
      modal.show();
    });
  });

  $('#subscriptionRows').on('click', '.delete-sub', function () {
    const id = $(this).data('id');
    if (!window.confirm('Delete this subscription?')) return;
    $.ajax({
      url: `/api/subscriptions/${id}/`,
      method: 'DELETE',
      headers: { 'X-CSRFToken': csrfToken() }
    }).done(loadSubscriptions);
  });

  $('#subscriptionRows').on('click', '.mark-used', function () {
    const id = $(this).data('id');
    $.ajax({
      url: `/api/subscriptions/${id}/mark-used/`,
      method: 'POST',
      headers: { 'X-CSRFToken': csrfToken() }
    }).done(loadSubscriptions);
  });

  function runSimulator() {
    const ids = $('.sim-check:checked').map(function () {
      return Number($(this).val());
    }).get();
    if (!ids.length) {
      $('#simulatorResult').text('Select rows to simulate cancellation.');
      return;
    }
    $.ajax({
      url: '/api/savings-simulator/',
      method: 'POST',
      contentType: 'application/json',
      headers: { 'X-CSRFToken': csrfToken() },
      data: JSON.stringify({ subscription_ids: ids })
    }).done(function (data) {
      $('#simulatorResult').html(
        `Canceling ${data.selected_count} saves <strong>${money(data.monthly_savings)}/month</strong> and <strong>${money(data.annual_savings)}/year</strong>. New monthly total: <strong>${money(data.new_monthly_total)}</strong>.`
      );
    });
  }

  $('#subscriptionRows').on('change', '.sim-check', runSimulator);

  loadSubscriptions();
}

function initBudgetForm() {
  $('#budgetForm').on('submit', function (event) {
    event.preventDefault();
    $.ajax({
      url: '/api/budget-health/',
      method: 'POST',
      headers: { 'X-CSRFToken': csrfToken() },
      data: $(this).serialize()
    }).done(function () {
      window.location.reload();
    });
  });
}
