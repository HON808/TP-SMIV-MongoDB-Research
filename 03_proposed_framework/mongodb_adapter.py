import time
import copy

from pymongo.errors import DuplicateKeyError, WriteError
from full_validator import FullValidator


class MongoDBAdapter:

    def __init__(self, collection):

        self.collection = collection
        self.validator = FullValidator()

    def id_exists(self, student_id):

        result = self.collection.find_one(
            {"studentId": student_id},
            {"_id": 1}
        )

        return result is not None

    def insert_document(self, document):

        start = time.perf_counter()

        report = self.validator.validate(
            document,
            id_exists=self.id_exists
        )

        accepted = False
        rejection_stage = None
        error_code = None
        write_time_ms = None

        if not report.valid:

            rejection_stage = "application"

        else:

            write_start = time.perf_counter()

            try:

                self.collection.insert_one(
                    copy.deepcopy(document)
                )

                accepted = True

            except DuplicateKeyError as e:

                rejection_stage = "mongodb"
                error_code = e.code

            except WriteError as e:

                if e.code != 121:
                    raise

                rejection_stage = "mongodb"
                error_code = e.code

            finally:

                write_time_ms = (
                    time.perf_counter() - write_start
                ) * 1000

        total_time_ms = (
            time.perf_counter() - start
        ) * 1000

        return {
            "accepted": accepted,
            "rejection_stage": rejection_stage,
            "mongodb_error_code": error_code,
            "application_validation_ms":
                report.validation_time_ms,
            "mongodb_write_ms": write_time_ms,
            "end_to_end_ms": total_time_ms,
            "report": report.to_dict()
        }
