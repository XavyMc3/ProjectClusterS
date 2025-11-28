import type { APIRoute } from "astro";

const API_URL = import.meta.env.PUBLIC_API_URL || 'http://localhost:8000';

export const prerender = false;

export const POST: APIRoute = async ({ request }) => {
  try {
    const body = await request.json();
    const { dataset, algorithm, config } = body;

    if (!dataset || !algorithm || !config) {
      return new Response(JSON.stringify({
        error: 'Faltan parámetros requeridos'
      }), {
        status: 400,
        headers: { 'Content-Type': 'application/json' }
      });
    }

    // Llamar al backend Python con timeout
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 120000); // 2 minutos timeout

    try {
      const pythonResponse = await fetch(`${API_URL}/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        },
        body: JSON.stringify({
          dataset,
          algorithm,
          config
        }),
        signal: controller.signal
      });

      clearTimeout(timeoutId);

      if (!pythonResponse.ok) {
        const errorData = await pythonResponse.json().catch(() => ({ error: 'Error desconocido en el backend' }));
        throw new Error(errorData.error || `Error en backend Python: ${pythonResponse.status}`);
      }

      const pythonResults = await pythonResponse.json();

      if (!pythonResults.success) {
        throw new Error(pythonResults.error || 'Error en el análisis');
      }

      return new Response(JSON.stringify({
        success: true,
        results: pythonResults.results
      }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' }
      });
    } catch (error: any) {
      clearTimeout(timeoutId);

      if (error.name === 'AbortError') {
        throw new Error('El análisis tardó demasiado (timeout > 2 minutos). Intenta con un dataset más pequeño.');
      }

      console.error('Error de red:', error);
      throw error;
    }

  } catch (error) {
    console.error('Error en análisis:', error);

    if (error instanceof TypeError && (error.message.includes('fetch') || error.message.includes('network'))) {
      return new Response(JSON.stringify({
        error: `Backend Python no disponible. Asegúrate de que esté corriendo en ${API_URL}`
      }), {
        status: 503,
        headers: { 'Content-Type': 'application/json' }
      });
    }

    return new Response(JSON.stringify({
      error: error instanceof Error ? error.message : 'Error desconocido',
      details: error instanceof Error ? error.stack : undefined
    }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' }
    });
  }
};

