import { File, Paths } from 'expo-file-system';
import { Share } from 'react-native';
import {
  buildValidationCsv,
  buildValidationCsvFileName,
  ValidationCsvInput,
} from './validationCsv';

export interface ValidationExportResult {
  fileName: string;
  fileUri: string;
}

export async function exportValidationCsv(
  input: ValidationCsvInput
): Promise<ValidationExportResult> {
  const fileName = buildValidationCsvFileName(input);
  const exportFile = new File(Paths.document, 'pranascan-validation-exports', fileName);
  exportFile.create({ intermediates: true, overwrite: true });
  exportFile.write(buildValidationCsv(input));

  await Share.share(
    {
      title: 'PranaScan Validation CSV',
      url: exportFile.uri,
      message:
        'Validation CSV ready. The first columns are t_ms,r_mean,g_mean,b_mean for the offline validator; the remaining columns carry session metadata and on-device outputs.',
    },
    {
      subject: fileName,
    }
  );

  return {
    fileName,
    fileUri: exportFile.uri,
  };
}
