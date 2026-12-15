execute_process(
  COMMAND "${CLI}" --version
  RESULT_VARIABLE status
  OUTPUT_VARIABLE output
  ERROR_VARIABLE error
  OUTPUT_STRIP_TRAILING_WHITESPACE
)
if(NOT status EQUAL 0 OR NOT output STREQUAL "resonant ${VERSION}" OR NOT error STREQUAL "")
  message(FATAL_ERROR "Unexpected version response (exit ${status}): ${output}${error}")
endif()
