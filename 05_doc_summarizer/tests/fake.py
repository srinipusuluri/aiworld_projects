"""Stand-ins for a model, so tests run instantly."""
from langchain_core.language_models import FakeListChatModel
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda


class Scripted(FakeListChatModel):
    """Returns canned text, or a canned filled-in form."""
    form: object = None

    def with_structured_output(self, schema, include_raw=False):
        def fill(_):
            return {"parsed": self.form, "raw": AIMessage("")} if include_raw else self.form
        return RunnableLambda(fill)


def model(*texts, form=None):
    return Scripted(responses=list(texts) or ["ok"], form=form)
