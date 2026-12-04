package br.com.atria.dto.response;

import java.time.LocalDateTime;

/** Situação do modo roteiro: se está ligado e que horas o app acha que são. */
public record RoteiroResponse(boolean ativo, LocalDateTime agora) {
}
