# Resultados de pruebas · F3.1

**28 de noviembre de 2026, hora de Santo Domingo.** Verificación local en Windows con CPython 3.13.14 y `jsonschema 4.26.0` de la `.venv` ya fijada. Ejecución autorizada fuera del sandbox de terminal para junctions y pruebas stdio con procesos hijos. Las regresiones usan sus bases temporales. [Implementación](PHASE_3_1_IMPLEMENTATION_REPORT.md)

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

| Suite | Resultado |
| --- | --- |
| `test_audiovisual_contracts` | 20/20 correctas |
| `test_collaboration` | 10/10 correctas |
| `test_phase1_audit` | 17/17 correctas |
| Total | **47/47 correctas en 21,774 s**. Código de salida 0. |

### Pruebas de contrato aprobadas

- `test_adjacent_transitions_cannot_overlap_inside_scene`
- `test_audio_cannot_exceed_pcm_source_or_master_by_one_frame`
- `test_audio_metadata_and_timestamp_must_match_source_and_track`
- `test_benchmark_is_separate_and_contains_portable_unicode_paths`
- `test_caption_word_cannot_exceed_segment_or_track`
- `test_cli_normal_entry_point_and_malformed_json`
- `test_cut_cannot_overlap_and_transition_must_connect_neighbors`
- `test_derived_sample_count_must_stay_in_portable_integer_range`
- `test_design_tokens_and_safe_area_references`
- `test_duplicate_asset_must_reuse_existing_id`
- `test_engine_and_source_must_be_supported_and_match`
- `test_manifest_for_reference_sequence_checks_hash_origin_and_profile`
- `test_missing_and_changed_resources_fail_validation`
- `test_redundant_duration_cannot_override_derived_master`
- `test_reparse_point_cannot_escape_the_authorized_root`
- `test_transition_cannot_consume_entire_neighbor`
- `test_unsupported_fps_and_delivery_profile_are_rejected`
- `test_vertical_poc_derives_all_editorial_boundaries`
- `test_windows_path_aliases_and_root_escapes_are_rejected`
- `test_zero_duration_and_one_frame_overflow_are_rejected`

### Ejecución normal de los dos fixtures

| Caso | Lienzo y cadencia | Resultado |
| --- | --- | --- |
| Banco | 1080×1920 a 30/1 | 240 frames, 8 s, 384.000 muestras por canal. Corte en 90 y capa `[114,180)`. |
| PoC | 1080×1920 a 30/1 | 450 frames, 15 s, PCM 48 kHz y 720.000 muestras por canal. 165/165/150 frames brutos y dos solapamientos de 15. |
| Límites PoC | Inicio 0/150/300 | Offsets 5 y 10 s. Capa `[315,435)`, subtítulos `[15,435)`. Marcas 251.200 y 491.200 muestras. |

Las pruebas incluyen espacios y Unicode en la ruta, escape por junction, entradas inexistentes o alteradas, límites de un frame, temporalidad PCM, configuración incompatible, y validación de un manifiesto de prueba con PNG sintético generado en un directorio temporal. Las métricas de color, alfa efectivo y sonido presentado se medirán en los bloques posteriores. F3.1 no ejecutó renders ni benchmarks.
