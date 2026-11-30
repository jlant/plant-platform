from django.contrib import admin, messages
from simple_history.admin import SimpleHistoryAdmin

from .models import LegacyCodeAlias, ReasonCategory, ReasonCode


class NoDeleteMixin:
    """Downtime history refers to these records for years: deactivate instead of deleting."""

    def has_delete_permission(self, request, obj=None) -> bool:
        return False

    @admin.action(description="Activate selected")
    def activate(self, request, queryset):
        for obj in queryset:
            obj.is_active = True
            obj._change_reason = "Activated from the admin list"
            obj.save(update_fields=["is_active"])
        self.message_user(request, f"Activated {queryset.count()}.", messages.SUCCESS)

    @admin.action(description="Deactivate selected")
    def deactivate(self, request, queryset):
        for obj in queryset:
            obj.is_active = False
            obj._change_reason = "Deactivated from the admin list"
            obj.save(update_fields=["is_active"])
        self.message_user(request, f"Deactivated {queryset.count()}.", messages.SUCCESS)


@admin.register(ReasonCategory)
class ReasonCategoryAdmin(NoDeleteMixin, SimpleHistoryAdmin):
    list_display = ["code", "name", "downtime_type", "sort_order", "is_active"]
    list_filter = ["downtime_type", "is_active"]
    search_fields = ["code", "name", "description"]
    actions = ["activate", "deactivate"]

    def get_readonly_fields(self, request, obj=None):
        return ("code",) if obj else ()


class LegacyCodeAliasInline(admin.TabularInline):
    model = LegacyCodeAlias
    extra = 0
    fields = ["source", "legacy_code", "notes"]

    def has_delete_permission(self, request, obj=None) -> bool:
        # A wrong mapping can be corrected by editing it; it should not vanish.
        return False


@admin.register(ReasonCode)
class ReasonCodeAdmin(NoDeleteMixin, SimpleHistoryAdmin):
    list_display = ["code", "name", "category", "downtime_type", "requires_note", "is_active"]
    list_filter = ["category__downtime_type", "category", "is_active", "requires_note"]
    list_select_related = ["category"]
    search_fields = ["code", "name", "description", "legacy_aliases__legacy_code"]
    actions = ["activate", "deactivate"]
    inlines = [LegacyCodeAliasInline]

    def get_readonly_fields(self, request, obj=None):
        return ("code", "category", "created_at", "updated_at") if obj else ()

    @admin.display(description="Downtime type", ordering="category__downtime_type")
    def downtime_type(self, obj: ReasonCode) -> str:
        return obj.category.get_downtime_type_display()


@admin.register(LegacyCodeAlias)
class LegacyCodeAliasAdmin(SimpleHistoryAdmin):
    list_display = ["source", "legacy_code", "reason_code"]
    list_filter = ["source"]
    list_select_related = ["reason_code"]
    search_fields = ["legacy_code", "reason_code__code", "reason_code__name"]

    def has_delete_permission(self, request, obj=None) -> bool:
        return False
